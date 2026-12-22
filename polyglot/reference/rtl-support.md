# RTL (Right-to-Left) Support Guide

Comprehensive guide for supporting RTL languages (Arabic, Hebrew, Farsi, Urdu).

---

## CSS Logical Properties

The foundation of RTL support. Logical properties automatically flip for RTL layouts.

Replace every physical `left`/`right` property and value with its inline equivalent (`margin-inline-start`, `inset-inline-end`, `text-align: start`, `border-inline-start`, `float: inline-start`). Leave block-axis properties (`margin-top`) alone unless the UI supports vertical writing modes.

---

## Dynamic dir Attribute

Set `dir` and `lang` on `<html>` from the resolved locale during server rendering; setting them in an effect flashes the wrong layout. RTL languages: `ar`, `he`, `fa`, `ur`. Derive the direction from the canonical language subtag, so `ar-EG` matches.

---

## Icon and Layout Flipping

### Icons That Should Flip

Flip arrows, chevrons, and back/forward icons with `transform: scaleX(-1)` under `[dir="rtl"]`. Keep checkmarks, clocks, media controls, and logos as they are.

---

## Bidirectional Text (Bidi)

- Phone numbers, emails, URLs, and code: wrap in an element with `dir="ltr"` and `unicode-bidi: isolate`.
- User-generated content of unknown direction: `<bdi>` or `dir="auto"`.
- Use `isolate`, not `embed`; `embed` lets the inner text reorder its neighbors.

---

## RTL Testing Checklist

### Layout
- [ ] Text alignment flips correctly (start/end)
- [ ] Margins and padding flip correctly
- [ ] Flexbox/Grid items reorder correctly
- [ ] Scroll direction is correct

### Icons
- [ ] Directional icons (arrows, chevrons) flip
- [ ] Non-directional icons remain unchanged
- [ ] Icon + text spacing is correct

### Forms
- [ ] Input text direction is correct
- [ ] Label alignment is correct
- [ ] Error messages align correctly
- [ ] Placeholder text direction is correct

### Navigation
- [ ] Back/forward buttons flip
- [ ] Breadcrumbs read right-to-left
- [ ] Menu items align correctly
- [ ] Dropdown menus open in correct direction

### Content
- [ ] Mixed LTR/RTL content displays correctly
- [ ] Phone numbers display LTR
- [ ] Email addresses display LTR
- [ ] URLs display LTR

### Testing Tools
- Chrome DevTools: Force RTL with `document.dir = 'rtl'`
- Browser extensions: RTL toggle extensions
- Pseudo-locale: Use RTL test locale

## I18n Test Automation

### Pseudo-Locale Generation

Generate pseudo-localized strings that expand text by 30-40% and replace characters with accented variants to detect layout overflow before real translations arrive.

Protect every `{…}` / `{{…}}` placeholder and ICU keyword from replacement, and wrap the result in markers such as `[!! … !!]` so truncation is visible.

### Automated Checks

- Screenshot each key page for the source locale, one CJK locale, one RTL locale, and the pseudo-locale.
- Compare flattened keys of every locale against the source locale: no missing keys and no extra keys.
- On an RTL route, assert `html[dir="rtl"]` and that no horizontal overflow appears.
