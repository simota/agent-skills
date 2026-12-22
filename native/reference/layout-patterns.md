# Mac Window Layout Patterns

**Purpose:** Sidebar/toolbar/inspector decisions for Mac windows. SwiftUI container syntax is model-known.
**Read when:** Building a sidebar-driven Mac app window, adding a toolbar, adding an inspector panel, or auditing a window's layout against current Mac HIG.

---

## 1. Choosing the Container

| Need | Use |
|------|-----|
| Navigation over a hierarchy (sidebar → list → detail) | `NavigationSplitView`, 2 or 3 columns |
| Properties of the current selection | `.inspector()` — not another list of things to select |
| Two peer panes (editor + preview, comparison) | `HSplitView` / `VSplitView` (macOS-only) |
| Genuinely tabular, multi-attribute rows | `Table` over `List` |
| One flat, non-navigational surface (preferences pane, tool palette) | Plain `VStack`/`Form` in a `Window` or `Settings` scene; do not force a sidebar |

- Do not use `NavigationView` for new sidebar layouts.
- Never nest `NavigationSplitView` inside a `NavigationStack`; put the stack inside the `detail:` closure.
- A sidebar `List` needs `.listStyle(.sidebar)` to get the expected selection and header styling.

## 2. Toolbar

- `.primaryAction` holds the single most common action. It sits at the leading edge on macOS, unlike iOS trailing.
- Use `ToolbarItemGroup` for controls that read as one cluster.
- Verify any `.toolbarRole` effect visually on macOS before relying on it.

## 3. Inspector and Search

- Always provide a toolbar toggle for `.inspector()`: it does not auto-collapse the way sidebar columns do.
- Inside a view that contains a `NavigationStack`, the inspector extends to the window's full height; verify visually.
- On macOS, choosing a suggested search token does not replace the visible results as it does on iOS; tokens and results stay visible together.

## 4. Table

- A `TableColumn` without a `value:` key path is not sortable.
- Persist user column order, width and visibility with `TableColumnCustomization` and stable per-column identifiers.
- Every column specifies a `min` width.

## 5. Liquid Glass Adoption (macOS 26 and later)

- Recompiling an existing SwiftUI app against the macOS 26 SDK gives `NavigationSplitView` sidebars and `.toolbar` content Liquid Glass automatically — no code changes required for the standard chrome.
- The macOS Tahoe sidebar renders as a floating Liquid Glass panel with rounded corners that reflect/refract underlying content; toolbars adopt the same material and auto-size to content.
- `.backgroundExtensionEffect()` (macOS 26+) lets a view extend visually outside the safe area without clipping, for content that should read as flowing behind the glass sidebar/toolbar.
- **Chrome only** — never apply `.glassEffect()`/`GlassEffectContainer` to content views (document body, list rows, canvas). This mirrors the SKILL-level Liquid Glass scope rule (see `native/SKILL.md` Core Contract and `reference/mac-hig.md`).
- **Pre-26 fallback**: on Sonoma/Sequoia targets, `NavigationSplitView`/`.toolbar` render with the standard (non-glass) macOS sidebar/toolbar material — no fallback code is needed since the glass rendering is automatic-and-additive on 26, not a separate code path, but verify legibility/contrast manually on both OS versions before shipping a design that assumes translucency.


## 6. Density and Resize

- `.regular` for primary window chrome; `.small` for inspector panels and dense utility rows. Set `.controlSize` once at the container level.
- Set column `min` widths low enough that `NavigationSplitView` collapses gracefully rather than clipping content.
- Test at the practical minimum window size (roughly 600–800pt wide for a utility window, larger for a 3-column document app), not only at the design's ideal size.

Full chrome audit criteria → `reference/mac-hig.md`.
