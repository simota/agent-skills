# Menu Bar & Commands

**Purpose:** Mac menu-bar rules — standard structure, reserved shortcuts, focus-driven enablement, contextual menus, and `MenuBarExtra` interaction. `Commands` API syntax and the `CommandGroupPlacement` list are model-known.
**Read when:** Building or auditing a Mac app's main menu, adding menu commands, wiring keyboard shortcuts, or building a menu-bar-only utility's interaction model.

---

## 2. `CommandGroup` / `CommandMenu` / `CommandGroupPlacement`

To *add* an item near an existing one, use `.before`/`.after`. `.replacing` removes the system default items entirely, including ones users expect — replacing `.newItem` drops the standard "Open Recent" submenu unless you rebuild it.

---

## 3. HIG Standard Menu Structure

| Menu | Free for the system (do not rebuild) | Must be built by the app |
|------|----------------------------------------|----------------------------|
| **AppName** | About, Services, Hide/Hide Others/Show All, Quit | Settings… (if using `Settings` scene, wired automatically), custom app-info items |
| **File** | New Window (from `WindowGroup`), Close | New (document type), Open, Open Recent, Save/Save As/Revert/Duplicate, Print, document-specific import/export |
| **Edit** | Undo/Redo (free when using `UndoManager`/`NSTextView`-backed fields), Cut/Copy/Paste/Select All (free for standard text controls) | Find (custom find UI), app-specific edit actions |
| **Format** | — (entire menu is app-defined) | Font, text/rich-content formatting — only include this menu if the app edits formatted content |
| **View** | Toolbar/Sidebar visibility toggles (free when using `.toolbar`/`NavigationSplitView`) | Custom view-mode toggles, zoom |
| **Window** | Minimize, Zoom, Bring All to Front, open-window list (all free from scene infrastructure) | — (rarely needs additions) |
| **Help** | Search field (Spotlight-for-help, see §8) | App-specific help menu items |

Do not port an iOS tab-bar / navigation-title mental model onto this structure — macOS menu commands are the primary discoverability surface for actions that don't fit a toolbar button.

---

## 4. Keyboard Shortcut Conventions

- Do not repurpose ⌘N, ⌘O, ⌘S, ⌘⇧S, ⌘W, ⌘Q, `⌘,` (Settings), ⌘Z / ⌘⇧Z, ⌘X / ⌘C / ⌘V, ⌘A, ⌘F or ⌘P.
- Never bind system-reserved combinations (⌘H, ⌘M, ⌘Tab and their ⌥ variants). SwiftUI does not stop you, but the OS may intercept first.
- Shortcuts without ⌘ are discouraged outside game/tool-palette contexts because they collide with text input.

---

## 5. Focused-Value-Driven Enable/Disable

Commands disable themselves when there is no valid target, driven by what is focused rather than global app state, so the menu stays correct across windows. Prefer `focusedSceneValue` for document-level "what is the user working on" state (it survives when no subview has keyboard focus); reserve `focusedValue` for view-local focus such as the selected table row.

---

## 6. Contextual Menus — `.contextMenu`

Contextual menus supplement main-menu commands, never replace them: every contextual action a power user needs regularly is also reachable from the menu bar with a keyboard shortcut.

---

## 7. `MenuBarExtra` Interaction Rules

Scene setup lives in `reference/scenes.md` §5 — this section covers interaction conventions once the scene exists.

- `.menu` style items behave like standard menu items: click to invoke, no persistent hover state beyond system menu highlighting.
- `.window` style content must supply its own dismiss trigger (e.g. a close button, or dismissing on the relevant action) — clicking outside the popover dismisses it, but there is no system-provided "Done" affordance.
- Do not nest a `MenuBarExtra` `.window`-style popover more than one level deep with further popovers — this is disorienting and not a native macOS pattern.
- If the app also has regular windows, keep `MenuBarExtra` commands consistent with the main menu (same labels, same keyboard shortcuts where both are reachable) rather than diverging vocabulary.

---

## 8. Help Menu

The Help menu's search field indexes menu items by title automatically. Replace `.help` only to add app-specific help links.

---

## 9. Localization Concerns

- Every command title is localized; run a pseudo-localization pass, because inline English strings inside `Commands` closures are a common miss.
- Do not translate shortcut letters blindly; verify reachability and system-shortcut collisions per keyboard layout.
- Do not reorder top-level menus for RTL languages.
