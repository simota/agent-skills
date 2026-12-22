# Mobile Emulation

Reference for Vector's `mobile` recipe. Covers device descriptors, viewport / UA / touch / geolocation / timezone configuration, network throttling, iOS Safari / Android Chrome divergence, and validation patterns.

> **Emulation is not equivalent to a real device.** Camera, biometrics, push notifications, WebGL precision, and battery-related behaviors require real-device testing or BrowserStack / Sauce Labs Real Device Cloud.

---

## 1. Built-in Device Descriptors

Start from `devices[...]` in `@playwright/test`; check the installed version's list before naming a model. Set `viewport`, `userAgent`, `deviceScaleFactor`, `isMobile`, and `hasTouch` together when no descriptor fits, plus `locale`, `timezoneId`, `geolocation` with its permission, `colorScheme`, and `reducedMotion` when the task depends on them.

iOS descriptors run Playwright's WebKit build, not iOS Safari. For true iOS behavior use BrowserStack, Sauce Labs, or the Xcode Simulator.

---

## 2. Touch Gestures

Playwright has `tap()` but no page-level swipe, long-press, or pinch. Dispatch real touch sequences through CDP `Input.dispatchTouchEvent`; repeated `touchscreen.tap()` calls are separate taps, not a swipe.

---

## 3. Network Throttling

Throttle through CDP `Network.emulateNetworkConditions` and `Emulation.setCPUThrottlingRate` (4x for low-end mobile). CDP works in Chromium only, so WebKit descriptors run unthrottled. Record the exact throughput, latency, and CPU rate in the report.

---

## 4. iOS Safari vs Android Chrome Divergence

| Concern | iOS Safari | Android Chrome | Mitigation |
|---|---|---|---|
| `100vh` includes URL bar | Yes (jumps when scrolling) | No | Use `100dvh` (dynamic viewport) |
| `position: sticky` | Sometimes broken in scroll containers | Works | Test both; fallback to JS scroll listener |
| `backdrop-filter` | Spotty older iOS | Works | Provide solid fallback |
| Smooth scroll inertia | Native momentum | Less momentum | `-webkit-overflow-scrolling: touch` (legacy) |
| Date input | Native picker, no styling | Some styling | Custom date picker for cross-platform parity |
| File input camera capture | `<input type="file" accept="image/*" capture="environment">` | Same | Test on real device |
| Push notifications | Limited (PWA from iOS 16.4 only on home-screen apps) | Full | Document limitation |
| WebGL extensions | Subset of Android | Most extensions | Feature-detect each |
| Hover state on tap | Yes (sticky) | No | Disable `:hover` styles for touch via media query |
| Audio autoplay | Blocked without gesture | Mostly blocked | User-gesture-gated audio init |
| Vibration API | Not supported | Supported | Feature-detect |
| `position: fixed` + virtual keyboard | Element pushed up, often clipped | Better behavior | Use `visualViewport` API |
| Form autofill UI | Yellow background highlight | None | Document expected behavior |

## 5. Touch Target Validation

### Minimum sizes
- iOS HIG: **≥ 44 × 44 pt**
- Material Design: **≥ 48 × 48 dp**
- WCAG 2.5.5 (AAA): **≥ 44 × 44 px**, with 8px minimum spacing

## 6. Mobile-Specific Test Patterns

- Orientation: use the `<device> landscape` descriptor in a separate context.
- Virtual keyboard: emulation does not open one. Check keyboard-aware layout on a real device.
- Safe-area insets: verify notch layouts on a real device.

---

## 7. What Emulation Cannot Test

| Feature | Why emulation fails | Real-device required |
|---|---|---|
| Camera / biometrics | No hardware emulation | Yes |
| Push notifications | Requires device APNs/FCM | Yes |
| WebGL precision | Desktop GPU vs mobile GPU differs | Recommended |
| Battery API behaviors | No power source emulation | Yes |
| Performance under thermal throttling | No thermal model | Yes |
| Real iOS WebKit quirks | Playwright WebKit is not iOS Safari | Yes |
| Carrier-specific features (RCS, MMS) | No carrier emulation | Yes |
| Gestures with edge swipes (back gesture) | OS-level gesture | Yes |

For these: use BrowserStack Real Device, Sauce Labs Real Devices, or local hardware via WebDriver Agent (iOS) / ADB (Android).

---

## 8. Decision Walkthrough Template

```
Target device: ____________________
Built-in descriptor: __________ (or "custom")
Viewport: ___ x ___
DPR: ___
Locale: ____ Timezone: ____ ColorScheme: ____

Network throttling: Slow3G / Fast3G / 4G / unmetered
CPU throttling: 1x / 4x / 6x

Touch tests required:
  □ Tap targets ≥ 44px
  □ Spacing ≥ 8px
  □ Swipe gestures
  □ Long press

Cross-OS divergence checks:
  □ 100vh / 100dvh handling
  □ position: sticky in scroll containers
  □ Hover-only desktop interactions have mobile fallback
  □ Audio/video autoplay gated by user gesture
  □ Virtual keyboard does not obscure critical UI

Real-device fallback needed for:
  □ Camera / file capture
  □ Push notifications
  □ WebGL-heavy 3D
  □ Biometrics / WebAuthn
```
