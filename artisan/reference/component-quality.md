# Component Quality

Accessibility, error/loading states, form validation, styling strategy, and component checklist.

---

## 1. Accessibility Patterns

Use semantic HTML first, ARIA only to fill gaps. Composite widgets follow the ARIA APG keyboard contract (arrows, Home/End, roving tabindex); modals use `<dialog>` with focus trap and focus return. Implementation workflow: `a11y-implementation.md`.

### WCAG 2.2 Requirements

| Criterion | Level | Requirement | Implementation |
|-----------|-------|-------------|----------------|
| 2.4.11 Focus Not Obscured (Minimum) | AA | Focused element not fully hidden by sticky headers/footers | `scroll-padding-top` for sticky headers; z-index management |
| 2.4.12 Focus Not Obscured (Enhanced) | AAA | Focused element not even partially hidden | Scroll-into-view logic on focus |
| 2.5.7 Dragging Movements | AA | Any drag operation must have a single-pointer alternative | Add click/tap alternative for all drag interactions |
| 2.5.8 Target Size (Minimum) | AA | Interactive targets ≥ 24×24 CSS px (or ≥ 24px spacing) | `min-w-6 min-h-6` or `gap-2` between small targets |
| 3.3.7 Redundant Entry | A | Don't re-ask info already provided in same session | Pre-fill from earlier steps; use session storage |
| 3.3.8 Accessible Authentication (Minimum) | AA | No cognitive function test for auth (unless alternative exists) | Support paste in password fields; allow password managers |
| 3.3.9 Accessible Authentication (Enhanced) | AAA | No cognitive function test at all for auth | Passkeys, WebAuthn, or copy-paste friendly flows |

Recommended target size is 44×44 px; 24×24 px is the AA minimum.

---

## 2. Error State Patterns

- Error boundary fallback uses `role="alert"`, a user-friendly message, and a "Try again" action that resets the boundary and the affected queries.
- Inline field errors: `aria-invalid` plus `aria-describedby` pointing at an error element with `role="alert"`.

---

## 3. Loading State Patterns

- Skeleton container carries `aria-busy="true"` and a label; individual skeleton blocks are `aria-hidden="true"`.
- Resolve every async view in this order: loading → error → empty → content.

---

## 4. Form Validation

Each field wires a `<label>`, `aria-invalid`, and an `aria-describedby` that lists the error and help-text IDs; required state is announced to screen readers, not shown by an asterisk alone.

---

## 5. Styling Strategy

| Approach | Best For | Trade-offs |
|----------|----------|------------|
| **Tailwind CSS v4** | Rapid development, utility-first | CSS-first config (`@theme`), fast builds (100x+), Container Queries built-in |
| **CSS Modules** | Component isolation | True scoping, familiar CSS; more files |
| **Zero-runtime CSS-in-JS** | Type-safe styles, no runtime cost | Vanilla Extract (stable), StyleX (Meta), Panda CSS |
| **Vanilla CSS** | Simple projects | No dependencies; manual organization |

### Tailwind CSS v4 Changes

| v3 | v4 | Notes |
|----|-----|-------|
| `tailwind.config.js` | `@theme` in CSS | CSS-first configuration |
| `@apply` in config | `@utility` directive | Custom utilities in CSS |
| `shadow-sm` | `shadow-xs` | Size scale shifted down |
| `rounded-sm` | `rounded-xs` | Size scale shifted down |
| `ring` | `ring-3` | Explicit width required |
| `@screen md` | `@media (width >= 768px)` | Standard CSS media queries |

---

## 5b. Modern CSS Rules

- Use `popover` for non-modal overlays and `<dialog>` for modal overlays; pair `popover` with CSS anchor positioning (`position-try-fallbacks`) instead of a JS positioning library.
- Prefer `@scope` for new components when the project targets modern browsers and has no scoping convention yet.
- `text-wrap: balance` for headings, `pretty` for body text.
- CSS `if()`, native masonry layout, and `sibling-index()` / `sibling-count()`: check the project's browser targets and always provide an `@supports` fallback.

---

## 5c. Production UI Patterns

### Split-View / Three-Panel Layout

**Rule**: Use `react-resizable-panels` for drag-to-resize. Persist widths in localStorage. Collapse sidebar to 56px icons-only mode on narrow viewports. Keyboard shortcut `[`/`]` to toggle panels.

### Inline Editing (Click-to-Edit)

**Rule**: Show hover indicator (background change). Use `contentEditable` for rich text. Validate on blur.

### Optimistic UI (React 19)

**Rule**: Show subtle visual distinction for pending items (lower opacity). Always implement rollback. Only for high-confidence ops (>99% success). Never for payments or destructive actions.

### Drag-and-Drop Libraries

| Library | Best For | Size |
|---------|----------|------|
| `@dnd-kit/react` | Flexible, accessible, customizable | ~10KB |
| `pragmatic-drag-and-drop` (Atlassian) | Headless, HTML5 DnD API | ~5KB |
| `@hello-pangea/dnd` | Drop-in react-beautiful-dnd replacement | ~30KB |

**Rule**: Always support keyboard DnD (Space to pick up, arrows to move). Show clear drop indicators. Animate shifting items.

### Context Menu (Right-Click)

**Rule**: Use Radix `ContextMenu` or shadcn/ui. Group with separators. Show shortcuts. Destructive actions last, in red. ≤10 items per level.

### Multi-Select & Bulk Actions

**Rule**: Floating action bar with count ("3 selected") + bulk actions. Support "Select all". Confirm destructive bulk ops.

### AI Streaming Text

**Rule**: Use `useChat` from `@ai-sdk/react` and render `message.parts`; `ai/react` no longer exists. Show typing indicator for first token. Render at consistent ~200 chars/sec regardless of chunk size. Allow scroll during streaming. Support stop generation.

### AI Prompt Input

**Rule**: Auto-expand to max height then scroll. Submit with Enter, newline with Shift+Enter. Support paste for images.

### AI Response Actions

**Rule**: Copy shows "Copied!" briefly. Regenerate creates branch, not overwrite. Show loading during regeneration.

### Content Preview on Hover

**Rule**: 300ms open delay, 100ms close grace period. Fetch OG metadata server-side, cache aggressively.

### Key Library Map

| Category | Library |
|----------|---------|
| Command Palette | `cmdk` |
| Drag & Drop | `@dnd-kit/react` |
| Context Menu | Radix `ContextMenu` |
| Hover Cards | Radix `HoverCard` |
| Bottom Sheet (web) | `vaul` |
| AI Chat | Vercel AI SDK (`ai` + `@ai-sdk/react`) |
| Virtual Lists | `@tanstack/virtual` |
| Resizable Panels | `react-resizable-panels` |
| Toast | `sonner` |
| Forms | React Hook Form + Zod |

---

## 5d. Visual UI Pattern Knowledge Base

### Bento Grid Layout

**Rule**: Bento grids are for feature showcases, dashboards, and portfolios. Not for content-heavy pages. Visual hierarchy comes from cell size — largest cell = highest priority.

### Glassmorphism → Liquid Glass

**Rule**: Keep blur 8-15px (GPU cost scales exponentially). Liquid Glass uses SVG `feDisplacementMap` for refraction — progressive enhancement only.

### Command Palette (⌘K Pattern)

**Rule**: Use `cmdk` (pacocoursey) or shadcn/ui `<Command />`. Combine fuzzy search + section grouping + keyboard-first navigation. Benefits both power users (O(1) access) and beginners (discoverable).

### Notification Hierarchy

| Level | Component | Auto-dismiss | Action | Use For |
|-------|-----------|-------------|--------|---------|
| Ambient | Status bar | No | View | Ongoing state (uploading, syncing) |
| Informational | Toast | 3-5s | None | Success confirmation |
| Actionable | Snackbar | 5-10s | Undo/Retry | Reversible actions |
| Critical | Dialog/Banner | No | Acknowledge | Errors, destructive confirmations |

**Rule**: `role="status"` + `aria-live="polite"` for toast/snackbar. Never stack >3 notifications. Error toasts: never auto-dismiss.

### Claymorphism

**Rule**: Suitable for playful/educational contexts. Avoid for data-heavy or professional tools (contrast issues). Always verify WCAG contrast.

---

## 6. Layout Restraint Rules

When building page-level components or landing pages, enforce these composition constraints to avoid generic AI-generated layouts.

### Card Usage

- **Do NOT default to card grids** for features, benefits, or static content
- Cards are for **interactive, actionable, comparable items** only (products, projects, settings groups)
- If content is static text, use sections with spacing and typography hierarchy instead

### Section Purpose

- **1 section = 1 purpose** — if a section serves two jobs, split it
- Every `<section>` should have a nameable purpose (e.g., "hero", "social-proof", "features", "final-cta")
- Use `data-purpose` attribute for auditability

### Layout Anti-Patterns to Reject

| Pattern | Code Signal | Fix |
|---------|------------|-----|
| Card grid in hero | `grid grid-cols-3` at page top | Single hero composition |
| Pill cluster | `flex flex-wrap gap-2` with short text | Categorized list or text group |
| Stat strip | 3-4 sibling `<div>` with large numbers | Stats in narrative context |
| Icon row | `grid grid-cols-4` with icon + text | Feature sections with descriptions |

→ Full patterns: `reference/ai-frontend-patterns.md`

---

## 7. Component Checklist

### Functionality
- [ ] All props typed with TypeScript
- [ ] Sensible default props
- [ ] Edge cases handled (empty, loading, error states)
- [ ] Form validation with clear feedback

### Accessibility
- [ ] Semantic HTML elements
- [ ] ARIA attributes where needed
- [ ] Keyboard navigation works
- [ ] Focus management correct
- [ ] Color contrast meets WCAG AA
- [ ] Touch targets ≥ 24×24px (WCAG 2.5.8)
- [ ] Focus not obscured by sticky elements (WCAG 2.4.11)
- [ ] Drag operations have single-pointer alternative (WCAG 2.5.7)
- [ ] Auth flows allow paste / password managers (WCAG 3.3.8)

### Performance
- [ ] No unnecessary re-renders
- [ ] Large lists virtualized
- [ ] Images optimized (next/image, lazy loading)
- [ ] Code splitting for large components

### Testing
- [ ] Testable in isolation
- [ ] Key interactions have test coverage
- [ ] Accessibility tests pass

### Code Quality
- [ ] No `any` types
- [ ] Consistent naming conventions
- [ ] Single responsibility principle

**Source:** [WCAG 2.2 W3C Recommendation](https://www.w3.org/TR/WCAG22/) · [WCAG 2.2 New Success Criteria](https://www.w3.org/WAI/standards-guidelines/wcag/new-in-22/) · [Tailwind CSS v4 Upgrade Guide](https://tailwindcss.com/docs/upgrade-guide) · [ARIA APG Patterns](https://www.w3.org/WAI/ARIA/apg/patterns/) · [Zod v4 Release Notes](https://zod.dev/v4) · [TanStack Form v1 Announcement](https://tanstack.com/blog/announcing-tanstack-form-v1)

---

## Per-Recipe Behavior Notes and VERIFY Gates (SKILL.md excerpt)

Each `**VERIFY**:` is the recipe-specific gate **in addition to** Artisan's universal discipline (TypeScript strict no `any`, error boundary + loading/error/empty states, a11y built-in, semantic HTML, ≤50 lines per change, INP < 200ms target).
- `component`: Single component implementation. Always include type safety, a11y, and error/loading states. Target <50 lines. **VERIFY**: TS strict with zero `any` (`unknown` + narrow); error/loading/empty states all handled; a11y wired (ARIA + keyboard + WCAG 2.2 target ≥24×24px); semantic HTML; testable in isolation; no manual `memo`/`useMemo`/`useCallback` when React Compiler is on.
- `state`: Classify state (Remote/URL/Local/Shared) during DESIGN, then select the optimal library. **VERIFY**: state explicitly classified (Remote/URL/Local/Shared) before library choice; state lives close to its usage; zero direct mutation; library-choice / new-dependency gated Ask First; primitives map to the signals model (atomic get/set, derived, effects) for migration safety.
- `form`: RHF + Zod v4 validation (or TanStack Form v1 for cross-framework/type-safe paths). Include error display, submission state, and accessibility. **VERIFY**: validation via RHF+Zod v4 (or TanStack Form v1); accessible error display (associated to fields, announced); submission/pending state shown; `useFormStatus` placed in a **child** of the `<form>` (never the same component — else `pending` stays false); errors user-friendly.
- `fetch`: TanStack Query v5 or SWR. Design caching strategy and error/loading states. **VERIFY**: data fetched via TanStack Query v5 / SWR / Server Components / React 19 `use()` — NEVER `useEffect` fetch (waterfalls + races); caching strategy defined; loading/error/empty states handled; no client-side storage of sensitive data.
- `rsc`: Lock Server/Client boundaries during DESIGN. Consider selective hydration and streaming. **VERIFY**: Server/Client boundary locked at DESIGN; `"use client"` only on interactive leaves (never wrapper/layout); React pinned to a CVE-2025-55182-patched version (19.0.1+/19.1.2+/19.2.1+; Next.js 15.0.5 / 15.1.9 / 15.2.6 / 15.3.6 / 15.4.8 / 15.5.7 / 16.0.7+ per release line are the floor for that CVE; ship on the latest patch: `react-patterns.md` → Security) before shipping Server Actions; streaming / selective hydration considered.
- `a11y`: Tactical WCAG 2.2 AA hardening of an Artisan-owned component or page — wire ARIA roles/labels, keyboard paths, focus management, and screen reader affordances. Verify target size (≥24×24px), focus appearance, and dragging alternatives. Scope is a single component/page; route to `Palette` for product-level usability/interaction redesign, and route to `Canon` for repo-wide WCAG gap audits. **VERIFY**: ARIA roles/labels + full keyboard path + focus management + SR affordances all present; WCAG 2.2 AA new criteria checked (target ≥24×24px, focus appearance, dragging alternative); scope held to one component/page (product redesign → Palette, repo-wide audit → Canon).
- `i18n`: Component-level i18n wiring inside a production frontend file — extract hardcoded strings to `t()`, use ICU MessageFormat for plurals/selects, apply `Intl.DateTimeFormat`/`NumberFormat` for locale-aware formatting, and switch physical properties to logical ones (`margin-inline-start`, `text-align: start`) for RTL safety. Stop at single-component scope; hand off to `Polyglot` for full i18n/l10n specialist work (extraction tooling, locale pipelines, translator workflow, ICU message catalogs at repo scale). **VERIFY**: zero hardcoded user-facing strings (all via `t()`); plurals/selects use ICU MessageFormat (not string concat); dates/numbers/currency via `Intl`; physical L/R properties switched to logical (RTL-safe); scope held to one component (repo-scale → Polyglot).
- `perf`: Frontend-component tuning inside a single component/page — apply memoization only when React Compiler is off or the compiler opts out, virtualize lists > ~100 rows with TanStack Virtual or react-window, split non-critical chunks with `next/dynamic` or `React.lazy`, and audit the route's bundle size. Measure INP/LCP before and after. Scope is one component or page; hand off to `Bolt` for cross-cutting frontend+backend performance work (rendering pipeline, server response, DB-backed waterfalls). **VERIFY**: INP/LCP measured before AND after (improvement shown, no regression); memoization added only when Compiler off / opts-out; lists >~100 rows virtualized; non-critical chunks dynamically imported; route bundle audited; scope held to one component/page (cross-cutting → Bolt).
