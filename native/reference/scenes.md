# SwiftUI macOS Scene Architecture

**Purpose:** Scene composition for Mac apps — `WindowGroup`, `Window`, `Settings`, `MenuBarExtra`, multi-window identity, state restoration, and the AppKit escape hatch. SwiftUI scene syntax is model-known.
**Read when:** Scaffolding a new Mac app's `App` struct, adding a second window type, building a menu-bar-only utility, or wiring window restoration.

---

## 1. Scene Type Decision Table

| Scene | Use for | Instances | Read next |
|-------|---------|-----------|-----------|
| `WindowGroup` | Main document/content window, duplicable by the user (⌘N / Window > New Window) | Many (one per `openWindow` call or Dock menu "New Window") | §2 |
| `WindowGroup(for:)` | Value-identified windows — one window per data item (e.g. one per note, one per project) | Many, keyed by value | §2.1 |
| `Window` | Exactly one instance — a dashboard, a fixed-purpose utility panel | Single, `openWindow(id:)` only re-focuses it | §3 |
| `Settings` | App preferences — always available via ⌘, regardless of which scene has focus | Single, OS-managed | §4 |
| `MenuBarExtra` | Menu-bar-resident app or companion UI, with or without a Dock icon | Single, lives in the menu bar | §5 |
| `DocumentGroup` | File-backed documents (`FileDocument`/`ReferenceFileDocument`, or legacy `NSDocument`) | Many, one per open file | `reference/documents.md` |
| `UtilityWindow` (macOS 15+) | Floating tool palette that stays above the main window; on earlier targets, an `NSPanel` via AppKit (§10) | Single | §3 |

**When NOT to use `WindowGroup`:** if the app only ever needs one window of a kind (a preferences-like dashboard, a single status monitor), use `Window` — `WindowGroup` implicitly wires up "New Window" duplication that doesn't make sense for a singleton surface.

---

## 2. `WindowGroup`

- `.windowResizability(.contentSize)` only for fixed-layout utility windows.
- `.defaultSize` / `.defaultPosition` set first-launch geometry only; later launches restore the user's geometry.
- `WindowGroup(for:)` re-focuses the existing window for a value instead of duplicating it. `openWindow` needs macOS 13, `dismissWindow` macOS 14.

---

## 3. `Window` — Single-Instance Scenes

A second `openWindow(id:)` re-focuses the existing window — the defining difference from `WindowGroup`.

---

## 4. `Settings` Scene

- SwiftUI wires App Name > Settings… (⌘,) automatically; do not hand-build a `CommandGroup(replacing: .appSettings)` unless replacing this default entirely.
- Structure it as a `TabView` with one pane per settings category (General / Accounts / Advanced).

---

## 5. `MenuBarExtra`

| Style | Rendering | Fits |
|-------|-----------|------|
| `.menu` (default) | Standard macOS menu — text, `Button`, `Divider`, `Toggle` only; button styles and images are ignored to match native menu chrome | Simple command lists |
| `.window` | Popover-style window from the menu bar icon; full SwiftUI view hierarchy, controls, layout | Rich status/control surfaces (player controls, dashboards) |

For a menu-bar-only app (no Dock icon, no regular window), pair `MenuBarExtra` with an agent-app activation policy — see §7. For a companion menu bar item alongside a normal windowed app, no activation-policy change is needed; the `MenuBarExtra` scene coexists with `WindowGroup`.

---

## 7. Agent / Accessory Apps

An app with no Dock icon and no menu bar of its own (menu-bar-utility, background helper) sets `LSUIElement` in `Info.plist`:

```xml
<key>LSUIElement</key>
<true/>
```

This maps to `NSApplication.ActivationPolicy.accessory` at runtime — no Dock tile, no app menu bar, but the app can still open windows and be activated programmatically or by clicking a window it owns.

| Policy | Dock icon | Menu bar | Can open windows |
|--------|-----------|----------|-------------------|
| `.regular` (default) | Yes | Yes | Yes |
| `.accessory` (`LSUIElement=true`) | No | No | Yes |
| `.prohibited` | No | No | No |

To switch policy at runtime (e.g. an app that starts as menu-bar-only and becomes regular when a window opens):

```swift
NSApp.setActivationPolicy(.regular)
```

---

## 8. State Restoration

| Mechanism | Use for |
|-----------|---------|
| `@SceneStorage` | Small per-window UI state (selected tab, sidebar selection) |
| `NSUserActivity` | *Which document/value* a window was showing; Handoff, Siri, Spotlight continuation |

`WindowGroup(for:)` scenes get value-based restoration for free as long as the value type is `Codable`.

---

## 9. `NSApplicationDelegateAdaptor`

Only for delegate callbacks with no SwiftUI equivalent (async termination, launch-time registration of hotkeys or XPC listeners, Dock menu). Menu-bar apps return `false` from `applicationShouldTerminateAfterLastWindowClosed`. Do not replicate what scenes already do.

---

## 10. AppKit Escape Hatch — Direct `NSWindow` Access

For properties SwiftUI does not expose (`collectionBehavior`, titlebar accessory, window level), use a small `NSViewRepresentable` that reads `view.window`, rather than scanning `NSApp.windows`. Full interop patterns → `reference/appkit-interop.md`.
