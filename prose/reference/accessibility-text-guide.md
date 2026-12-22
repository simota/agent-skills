# Accessibility Text Guide

Local rules for alt text, accessible names, announcements, and WCAG 2.2 copy. ARIA and HTML syntax is model-known.

> **Compliance context**: target WCAG 2.2 Level AA (ISO/IEC 40500:2025). The European Accessibility Act has been enforceable since 2025-06-28. Legal scope questions go to Canon.

## Alt Text

- Decorative: `alt=""`, never a missing attribute.
- Text in the image: include that text.
- Otherwise describe the function or information, not the appearance: "Search", not "Magnifying glass icon".
- Omit "image of". Chart: summary + key data. Complex diagram: brief alt plus `aria-describedby` long description.

## Accessible Names

1. Use visible text first; `aria-label` is the last resort.
2. Start with a verb and name the object: "Delete item 'Project Alpha'".
3. The accessible name must contain the visible label text.
4. Omit the role: "Close", not "Close button".
5. Link text stands alone: never "Click here" or a bare "Read more".

## Announcements

| Scenario | Announcement | Region |
|----------|-------------|--------|
| Form error | "Error: Email is required" | `aria-live="assertive"` |
| Loading | "Loading results..." | `aria-live="polite"` |
| Results count | "15 results found" | `aria-live="polite"` |
| Success | "Changes saved successfully" | `role="status"` |
| Page change | Document title update | `<title>` |

## WCAG 2.2 Copy Impact

| Criterion | Level | Text Impact |
|-----------|-------|-------------|
| **2.4.11 Focus Not Obscured (Minimum)** | AA | Sticky banners and toasts must not cover the focused control |
| **2.5.7 Dragging Movements** | AA | Name the non-drag alternative: "Drag to reorder, or use the up/down buttons" |
| **2.5.8 Target Size (Minimum)** | AA | Targets at least 24x24 CSS px; label text must fit |
| **3.2.6 Consistent Help** | A | Same help label, wording, and position on every page |
| **3.3.7 Redundant Entry** | A | Pre-fill and say so: "Using your saved address: [address]. Change" |
| **3.3.8 Accessible Authentication** | AA | No cognitive function test without an alternative |

- Never pre-fill passwords or payment CVV silently, and always give an edit path for pre-filled values.
- A drag alternative must work, not only be documented.

## Error Suggestion (3.3.3)

"[Field] must be [requirement]. Example: [concrete example]". Never "Invalid input", "Error in field", or a bare "Please try again".

## Error Prevention (3.3.4)

For legal, financial, or data-deletion actions, provide a review step and a confirmation dialog:

- Title: "Delete [item name]?" Body: "This will permanently delete [item]. You can't undo this."
- Confirm: "Delete [item name]". Cancel: "Keep [item name]". Never "OK / Cancel" for a destructive action.
- Cancel is the safe default. For a payment, show amount and recipient in the confirmation copy.

## Checklist

- [ ] Every image has alt text or `alt=""`
- [ ] Icon buttons have accessible names
- [ ] Form fields have visible labels, not only placeholders
- [ ] Errors and dynamic updates are announced
- [ ] One `h1`, no skipped heading levels; tables have captions and `scope`
- [ ] Color is not the sole indicator of meaning
- [ ] Help labels are identical across pages
- [ ] Pre-filled fields explain where the data came from
