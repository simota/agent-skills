# Apple Platform Performance Reference

Agent-specific slice for **Native** — measurement and optimization for iOS/iPadOS/macOS Swift + SwiftUI apps. Use the project's installed Xcode and deployment target; API differences by OS version are marked where they matter.

Load the CLI mechanics and general measurement contract only as needed:

- [`reference/xcrun-cli.md`](xcrun-cli.md) §3 — `xctrace` CLI invocations, `--launch` vs `--attach`, export/parse
- [`bolt/reference/profiling-tools.md`](../../bolt/reference/profiling-tools.md) — workload/build controls and language-level profiling handoff
- [`reference/modern-stack.md`](modern-stack.md) — `@Observable`, Swift 6.2/6.3 Approachable Concurrency, SwiftData baseline facts

The role of this reference: **what to measure before touching code, which SwiftUI/launch/memory/concurrency patterns cause the regressions Native ships, and how to wire perf budgets into field telemetry and CI.**

---

## 1. Measurement-first discipline

**Never optimize without a captured baseline.** Capture a trace on the target device class (not the simulator, not the newest device in the drawer) before and after any change; a "faster" diff with no before/after trace is not a verified fix.

### 1.1 Decision table — which Instrument answers which question

| Question | Instrument / template | Notes |
|----------|----------------------|-------|
| "Why did this view re-render / what's driving `body`?" | **SwiftUI** template (Instruments 26+) | Lanes: View Body, View Properties, Core Animation Commits, Time Profiler — shows exact view + update reason per frame |
| "Where is wall-clock CPU going?" | **Time Profiler** | Sample at 1ms; symbolicate against a dSYM that matches the binary UUID |
| "Where are allocations happening / growing?" | **Allocations** | Mark Generation to isolate one user action's delta |
| "Did anything leak?" | **Leaks** | Pair with Memory Graph Debugger in Xcode for retain-cycle traversal |
| "Did a frame miss its deadline?" | **Animation Hitches** | Reports hitch time ratio per interval; correlates with the render loop stages |
| "Is app launch slow, and in which phase?" | **App Launch** | Splits pre-main / post-main and marks `UIApplicationMain` / first-frame |
| "Is the raw frame rate or GPU-bound?" | **Core Animation** (FPS track) | Confirms whether a hitch is CPU-render-side or GPU-composite-side |
| "Is a network call the actual bottleneck?" | **Network** | `URLSession` `taskMetrics` overlay — DNS / TLS / TTFB / body transfer split |
| "Is the main thread blocked >250ms?" | **Hangs** | Distinct from Time Profiler — flags user-visible unresponsiveness specifically |
| "Is an actor/Task the bottleneck?" | **Swift Concurrency** template | Task lifetimes, actor hop visualization, priority inversions |

**Rule**: profile on-device → hypothesize → change one variable → re-profile. Trust the trace over intuition — SwiftUI's diffing and Swift's ARC make manual reasoning about "what re-renders" unreliable past trivial view trees.

### 1.2 CLI capture

Cross-reference `reference/xcrun-cli.md` §3 for full `xctrace` mechanics (`--launch` vs `--attach`, `export --xpath`). Quick pointers specific to the templates above:

```bash
# App launch trace (fresh process, not attach)
xcrun xctrace record --template 'App Launch' --launch -- /path/App.app/App

# Animation Hitches during a scripted UI test run
xcrun xctrace record --template 'Animation Hitches' --device <UDID> --attach <pid> --time-limit 30s

# SwiftUI instrument (Instruments 26+)
xcrun xctrace record --template 'SwiftUI' --launch -- /path/App.app/App
```

`xcrun xctrace list templates` is the source of truth for exact strings on the active Xcode install — template names have changed release to release (e.g. some Instruments versions list `SwiftUI System Trace` rather than `SwiftUI`); do not hardcode a string into CI without verifying it against the CI runner's Xcode.

---

## 2. SwiftUI render rules

Diffing, identity and Observation mechanics are model-known. What Native checks:

- `ForEach` uses a stable model ID — never `id: \.self` on a mutable struct, never the array index.
- `.id()` is scoped to the smallest node that needs identity reset, never a large container on frequent state change.
- A view reads only the `@Observable` fields it renders; splitting a large model is usually unnecessary because tracking is per-property.
- `.equatable()` only when `body` cost clearly exceeds `==` cost; verify with the View Body lane before and after — `==` on a large array can itself become the bottleneck.
- No `AnyView` for conditional branching; use `@ViewBuilder`.
- Async work keyed on a changing value uses `.task(id:)`, not a hand-managed `Task` in `.onChange(of:)`.
- `Self._printChanges()` is debug-only; strip before shipping.
- `@State private var model = Model()` once, at the owning view (ownership rule → `reference/boundaries.md`).

---

## 3. Launch time

- Measure pre-main and post-main separately (App Launch template). Post-main is normally the larger, more tractable share.
- Apple's longstanding guidance is first frame within ~400ms; Native's gate is in `SKILL.md` Core Contract.
- Every first-party dynamic framework used only by the main target is a static-linking candidate; count them with `xcrun otool -L App.app/App`.
- Anything not needed for the first rendered frame (analytics SDK init, prefetch, background sync setup) moves out of `App.init` / `didFinishLaunching` to a first-screen `.task { }`.
- SwiftData/Core Data container setup is a common hidden launch cost — open the store off the main actor when the schema doesn't gate first-frame content.
- Field launch data comes from MetricKit (§7) and Xcode Organizer's **Launch Time** report; Instruments only profiles the device under your hand.

---

## 4. Hitches & scrolling

- **Hitch time ratio** (hitch ms per second of interval): **< 5 ms/s** good; **5–10 ms/s** user-noticeable; **≥ 10 ms/s** treat as a blocking regression.
- Measure with the **Animation Hitches** template locally and MetricKit in the field — the field number is the one that matters for release gating.
- Check first: synchronous image decode on the main thread, `body` recomputation triggered by an unrelated state field, synchronous Core Data/SwiftData fetches during scroll, `GeometryReader` misuse. `UIImage(data:)` defers decode to first draw, on the main thread, unless pre-decoded.

---

## 5. Memory

### 5.1 Footprint limits and jetsam

Apple does not publish per-device-class limits; extensions get a substantially tighter limit than the foreground app. Profile on the target device class instead of budgeting to a memorized number.

### 5.2 Memory graph debugger + retain cycles

| Pattern | Cycle | Fix |
|---------|-------|-----|
| `@Observable` model capturing `self` in an escaping closure (e.g. stored `Task` or delegate callback) | Model → closure → model | `[weak self]` in the closure; unwrap at the top |
| SwiftUI `.onReceive`/Combine subscription stored on a class holding a strong reference back to the publisher's owner | Owner → subscription → owner | `weak` reference to owner, or scope the subscription to view lifetime via `.task`/`.onChange` |

### 5.4 Image/asset memory

Downsample at decode time, not after: `CGImageSourceCreateThumbnailAtIndex` with `kCGImageSourceThumbnailMaxPixelSize` set to display points × scale, and `kCGImageSourceShouldCache: false` on the source, so the full-resolution bitmap is never decoded.

---

## 6. Concurrency perf

Isolation syntax and policy → `reference/modern-stack.md` § Swift 6.2 Approachable Concurrency.

- CPU-bound work on default (MainActor-inherited) isolation blocks the UI despite `async`; it needs explicit `@concurrent`.
- Profile actor contention with the **Swift Concurrency** template — queueing time on the actor, not wall-clock per call.
- No unbounded `Task` per list item; use one structured `Task` or a bounded `TaskGroup`.
- A high-priority task that shows waiting rather than executing means low-priority work is running inline on the shared actor; move it to a separate actor.

---

## 7. Field telemetry

### 7.1 MetricKit

| Deployment target | API |
|-------------------|-----|
| iOS 27 / macOS 27 and later | `MetricManager` delivering `MetricReport` / `DiagnosticReport` as async sequences: `TimeToFirstDrawMetric`, `HitchTimeMetric`, `HangTimeMetric`, `PeakMemoryMetric`, `SignpostIntervalMetric`; app-state segmentation via `StateReporting` |
| Below 27 | `MXMetricManager` + `MXMetricManagerSubscriber`: `MXAppLaunchMetric`, `MXAnimationMetric`, `MXSignpostMetric`, `MXMemoryMetric` |

Reports arrive at most once per day; visionOS delivers diagnostics only. Wrap any interval you want in both local traces and field aggregates with a signpost.

### 7.3 Xcode Organizer regressions + CI perf budgets

- Check Xcode Organizer's **Launch Time**, **Hangs**, and **Disk Writes** reports on every release, not just when a user files a complaint.
- Treat cold-start / hitch-ratio / memory-footprint targets as **CI gates**: a scripted UI test captures an `App Launch` or `Animation Hitches` trace via `xctrace` and fails the build when the value regresses past a checked-in baseline. Parse with `reference/xcrun-cli.md` §3's `xctrace export --xpath`.

---

## 9. Routing rules

| Situation | Route to | Why |
|-----------|----------|-----|
| SwiftUI `body`/render/diffing perf, view-graph thrash, launch/hitch/memory on Apple platforms | **Native** (this file) | Platform- and framework-specific measurement + fix |
| Swift language-level perf: ARC, COW, generic specialization, `@inlinable`, autoreleasepool mechanics, Combine vs AsyncSequence cost model | **Bolt** (`bolt/reference/profiling-tools.md`) | Language/runtime level, not SwiftUI-specific |
| Algorithmic complexity, data-structure choice independent of platform | **Bolt** | General profiling discipline, cross-platform |
| Slow SQL query / Core Data fetch predicate / index design feeding a SwiftUI list | **Tuner** (query/index layer) → Native consumes the result | Query plan optimization is Tuner's domain; Native owns the render-side consumption |
| SLO/alerting on field launch-time or hitch-ratio regressions, dashboarding MetricKit aggregates over time | **Beacon** | Observability/SLO design, not one-off measurement |
| "This got slower sometime in the last N releases, bisect it" | **Trail** | Git-history/regression bisection is Trail's domain; Native supplies the metric to bisect against |
| New feature scaffolding that happens to need offline/persistence design | **Native** `offline` Recipe (`reference/patterns.md`) | Architecture decision, not a perf regression |

---

## Sources

- [MetricKit — Apple Developer Documentation](https://developer.apple.com/documentation/metrickit)
- [Optimize SwiftUI performance with Instruments — WWDC25](https://developer.apple.com/videos/play/wwdc2025/306/)
- [Analyze hangs with Instruments — WWDC23](https://developer.apple.com/videos/play/wwdc2023/10248/)
- [Avoid hitches and discover the Render Loop — WWDC21](https://a11y-guidelines.orange.com/en/mobile/ios/wwdc/nota11y/2021/21hitches/) (hitch time ratio bands)
