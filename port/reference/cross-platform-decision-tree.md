# Cross-Platform Decision Tree

Choose the right path **once** at SURVEY. After committing, drop the alternatives. This file exists to make the choice deliberate, not to keep cross-platform options alive forever.

Port's primary remit is **pure-native iOS + Android**. KMP-shared-logic is allowed as a **hybrid** option when the survey justifies it. Compose Multiplatform / RN / Flutter are documented here for completeness; if any of them is the right answer, Port stops — `Native` does not take cross-platform UI. RN / Flutter prototypes go to `Forge`; production cross-platform UI is out of roster scope and needs an external implementer.

---

## 1. The Paths

| Path | UI | Logic | Port's action |
|------|----|----|------|
| **Pure-Native** | SwiftUI + Compose | Per-platform Swift / Kotlin | Continue to `blueprint` |
| **KMP shared logic + Native UI** | SwiftUI + Compose | Kotlin Multiplatform shared business logic | Continue to `blueprint` |
| **Compose Multiplatform** | Compose for both iOS & Android | Kotlin Multiplatform | Stop |
| **React Native** | RN | TypeScript / React | Stop |
| **Flutter** | Flutter | Dart | Stop |
| **Capacitor / Tauri (web-shell)** | WebView | TS / Rust+TS | Stop |

Check current framework support and maturity in vendor release notes before scoring; do not score from memory.

---

## 2. Decision Tree

```
[Start]
  ↓
Q1: Does the project explicitly require pure-native iOS + Android UI?
  ├─ YES → Q2
  └─ NO  → Q5

Q2: Is shared business logic (≥60% pure logic, e.g., validation, parsing,
    pricing, sync engine) a major portion of the codebase?
  ├─ YES → Q3
  └─ NO  → ★ Pure-Native (no KMP)

Q3: Does the team have Kotlin fluency on both iOS and Android sides
    (or can pair iOS engineers with KMP-aware Android engineers)?
  ├─ YES → Q4
  └─ NO  → ★ Pure-Native (defer KMP for later refactor)

Q4: Is the shared logic portable (no UIKit/SwiftUI/AppKit deps,
    no Compose deps)?
  ├─ YES → ★ Hybrid: KMP-shared-logic + Pure-Native UI
  └─ NO  → ★ Pure-Native (refactor to extract pure logic first)

Q5: Is the UI almost identical on both platforms and a single team
    will own both?
  ├─ YES → Q6
  └─ NO  → ★ Pure-Native (route back to Q2 path)

Q6: Does the team have Kotlin (and Compose) experience?
  ├─ YES → ★ Compose Multiplatform
  └─ NO  → Q7

Q7: Does the team have strong React/TypeScript experience?
  ├─ YES → ★ React Native (New Architecture)
  └─ NO  → ★ Flutter (broad Dart expertise easier to hire than RN-specific)
```

End markers (★) are the recommended path.

If the user has explicitly asked for pure-native, **always finish at ★ Pure-Native or ★ Hybrid**. Q5+ branches are documented for reference only.

---

## 3. Scoring Matrix

Score each project on 1–5 against the table; sum the recommended path.

| Criterion | Pure-Native | KMP+Native UI | Compose MP | RN | Flutter |
|-----------|-------------|---------------|-----------|----|---------|
| Performance ceiling | ◎ 5 | ○ 4 | ○ 4 | △ 3 | ○ 4 |
| OS-specific feature access (Live Activities, App Intents, Glance, Apple Intelligence, Gemini Nano) | ◎ 5 | ○ 4 | △ 3 | △ 3 | △ 3 |
| Platform-specific UX divergence | ◎ 5 | ◎ 5 | × 1 | × 1 | × 1 |
| Code sharing potential | △ 2 | ◎ 5 | ◎ 5 | ◎ 5 | ◎ 5 |
| Apple HIG / Material 3 Expressive native feel | ◎ 5 | ◎ 5 | ○ 4 | ○ 3 | △ 3 |
| Build / CI complexity | ○ 4 | △ 3 | △ 3 | ○ 4 | ○ 4 |
| Hire-ability | ◎ 5 | ○ 4 | △ 3 | ◎ 5 | ○ 4 |
| Day-1 AI on-device APIs | ◎ 5 | ○ 4 | △ 3 | △ 3 | △ 3 |
| Existing React/TS asset reuse | × 1 | × 1 | × 1 | ◎ 5 | × 1 |
| Existing Kotlin asset reuse | × 1 | ◎ 5 | ◎ 5 | × 1 | × 1 |
| Time-to-MVP for two platforms | △ 2 | ○ 4 | ◎ 5 | ◎ 5 | ◎ 5 |
| Bundle size | ◎ 5 | ○ 4 | △ 3 | △ 3 | △ 3 |

Use this only for tie-breakers; the decision tree is the primary guide.

---

## 4. Pure-Native is the Right Answer When

- The product's value depends on **OS-specific surfaces**: Live Activities + Dynamic Island, App Intents + Apple Intelligence, Apple Watch / CarPlay companion, Widgets / Glance, Apple Vision Pro, Gemini Nano on-device AI.
- **Performance is critical** (60fps interactive lists, real-time canvas, gaming-adjacent).
- The team prefers **maximum platform feel** and is willing to maintain two implementations.
- The product is regulated and cross-platform abstractions add audit complexity.

## 5. Hybrid (KMP shared + Native UI) is the Right Answer When

- ≥60% of business logic is **platform-independent** (validation, sync engine, pricing, parsing, networking).
- Team has **Kotlin fluency** or willingness to onboard.
- Native UI freedom is still required (HIG / Material 3 Expressive native experiences).
- Team accepts the build-system complexity (Gradle on iOS via XCFramework / SPM bridge).

## 6. Pure-Native is the WRONG Answer When

- Startup MVP needs both platforms in **weeks**, not months.
- Web team has substantial React/TS investment and the UI is intentionally identical on both.
- Single small team (≤3 engineers) cannot sustain two codebases long-term.
- The product is a content-display app with minimal OS integration.

In these cases Port stops: RN / Flutter prototype → `Forge`; production → external implementer (out of roster scope).

---

## 7. Decision Output Skeleton

```markdown
# Cross-Platform Path Decision: <App Name>

## Choice
Path: ★ [Pure-Native | Hybrid (KMP+Native UI) | Compose Multiplatform | React Native | Flutter]

## Rationale
- Q1 result: …
- Q2 result: …
- Q3 result: …
- Q4 result: …
(Q5+ if applicable)

## Scoring (top 3 paths)
| Criterion | Chosen | Runner-up | Third |
| …         | …       | …         | …     |

## Why we did NOT choose
- [Path]: [reason]

## Risks acknowledged
- [Risk 1: e.g., team needs Kotlin training]
- [Risk 2: e.g., bundle size]

## Re-evaluation trigger
- Decide if/when this should be revisited (e.g., team size doubles, KMP iOS UI matures further, performance regression)

## Handoff
- If pure-native or hybrid → continue to Port `blueprint`
- If RN / Flutter / Compose Multiplatform → Port stops; RN / Flutter prototype → Forge; production → external implementer (out of roster scope)
```

This decision is journaled in `.agents/port.md` along with the date and the scoring snapshot. Future Port invocations on the same project should respect the decision unless explicitly revisited.

---
