# Modern macOS Stack Reference (2026)

**Purpose:** macOS baseline decisions for pure-native Mac apps (SwiftUI for macOS + AppKit interop). Shared Swift concurrency, `@Observable` and persistence policy lives in [`reference/modern-stack.md`](modern-stack.md) and applies unchanged.
**Read when:** Setting up a new Mac app, modernizing an existing one, or deciding on a macOS deployment target / API availability gate.

> Out of scope: Mac Catalyst (see `reference/catalyst-decision.md`), iOS/Android.

---

## 1. Toolchain

Xcode 27 (Swift 6.4) needs macOS Tahoe 26.6 or later on the development machine; this is independent of the app's deployment target. Verify the host requirement per point release. Apple has set no SDK floor for macOS uploads as of 2026-12-22.

---

## 2. Deployment Target

| Situation | Floor |
|-----------|-------|
| New Mac app, no legacy constraint | **Sequoia 15** — captures `.inspector()`, `SMAppService`, `UtilityWindow`, and modern `NavigationSplitView` behavior |
| Liquid Glass, Foundation Models, or `.icon` format as core features | **Tahoe 26** — do not attempt to backport these |
| Broad-reach utility / legacy AppKit codebase | **Sonoma 14** — confirm Apple still ships security updates for it and that no newer API is a hard requirement |

Design the component once and let system rendering vary (per `reference/mac-hig.md` §1); reserve `#available` gates for genuinely version-only capabilities.

---

## 3. API Availability Floors

| Building block | macOS |
|----------------|:---:|
| `NavigationSplitView`, `Settings`, `MenuBarExtra`, `Transferable`, `SMAppService`, `openWindow` | 13+ |
| `@Observable`, SwiftData, `.inspector()`, `dismissWindow` | 14+ |
| `UtilityWindow`, `.pointerStyle()` | 15+ |
| `.glassEffect()` / `GlassEffectContainer`, Foundation Models | 26+ |
| `MetricManager` (below 27 use `MXMetricManager`, macOS 12+) | 27+ |

---

## 4. Persistence on Mac

Every persistence choice is cross-checked against the App Sandbox baseline (`reference/sandbox-entitlements.md`):

- A Mac app silently loses file access across relaunch when security-scoped bookmarks aren't wired for locations outside its container. Re-resolve the bookmark on every launch.
- SwiftData / Core Data stores and `UserDefaults` live in the app container without extra entitlements; CloudKit sync and iCloud Documents need theirs.
- Add `keychain-access-groups` only when a helper tool or XPC service (`reference/xpc-helpers.md`) must share the same item.

---

## 5. Background Work on Mac

| Need | Mechanism |
|------|-----------|
| Periodic work while the app may not be frontmost | `NSBackgroundActivityScheduler` — not API-compatible with `BGTaskScheduler`; do not share an interface without an adapter |
| Work while the app isn't launched | LaunchAgent / LaunchDaemon via `SMAppService` |
| Privileged helper | XPC service + `SMAppService` (`reference/xpc-helpers.md`) |

---

## 6. Deprecations to Avoid in New Code

| Deprecated | Use instead |
|------------|--------------|
| `SMJobBless`, manual `launchctl` installs | `SMAppService` |
| `NSDocument`-only apps for new SwiftUI-first projects | `DocumentGroup` (exceptions → `reference/documents.md` §1) |
| `.icns`-only icons for Tahoe-and-later targets | `.icon` via Icon Composer (`reference/mac-hig.md` §13), plus a flat icon set for older targets |
| `ObservableObject` + `@Published` | `@Observable` |
| Broad file-system entitlements | Security-scoped bookmarks + Powerbox pickers |

---

## 7. Apple Silicon / Universal Binary

- **macOS 26 is the final release supporting Intel Macs; macOS 27 is Apple silicon only** ([Apple](https://developer.apple.com/news/?id=k1mtkt1k)).
- Ship the x86_64 slice only while the deployment target includes macOS 26 or earlier and Intel users are in scope. A macOS 27 floor builds arm64 only.
- Verify every SPM/XCFramework dependency ships a native arm64 slice.

---

## 8. On-device Intelligence

- Check `SystemLanguageModel.default.availability` at runtime: the model needs eligible hardware, Apple Intelligence enabled, and a supported region. `#available(macOS 26, *)` alone is not a gate. Design the fallback path.
- Server-side scale-out uses the same session API → `reference/claude-foundation-models.md`.

---

## 9. Choose This Stack When

| Situation | Stack choice |
|-----------|---------------|
| New Mac app | SwiftUI for macOS, `@Observable`, SwiftData, `NavigationSplitView` + `.inspector()` |
| Legacy AppKit codebase | Keep AppKit where it works; new features in SwiftUI via `NSHostingView`/`NSViewRepresentable` (`reference/appkit-interop.md`) |
| Menu-bar-only utility | `MenuBarExtra` + `LSUIElement` |
| Document-based app | `DocumentGroup` + `FileDocument`; SwiftData for non-document app state |
| Large-scale/perf-sensitive data, or a Core Data store with custom migrations | Core Data over SwiftData |
| Bringing an iPad app to Mac | `reference/catalyst-decision.md` first |

macOS reference index → `SKILL.md` § References.
