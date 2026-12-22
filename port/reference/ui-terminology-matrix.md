# UI Terminology Cross-Platform Matrix (Web ↔ iOS ↔ Android)

Translate Web UI component names into the nearest iOS / Android equivalents. Web column follows HTML/MDN + WAI-ARIA APG, iOS follows Apple Human Interface Guidelines (HIG), Android follows Material 3 / Jetpack Compose component names.

Use this matrix at `BLUEPRINT` when writing per-screen specs, parity matrices, or handoffs to `Native` — naming each control in the target platform's vocabulary prevents spec drift (e.g. a "modal" spec that a native engineer implements as the wrong surface). Pair with `platform-ux-adaptation.md` for behavioral adaptation; this file covers **naming** only.

**Correspondence:** ◎ near-synonym / ○ close / △ context-dependent / — no standard component (custom)

## Conversion Matrix

Only the terms whose naive translation goes wrong are listed. For any other control, use the target platform's own documented name.

| Category | Web term | iOS term | Android term | Match | Conversion notes |
|----------|----------|----------|--------------|:-----:|------------------|
| Screen structure | Page / Route / View | Screen / View / View Controller | Screen / Activity / Fragment / Composable | ○ | Design-level term is "screen"; implementation unit differs per OS. |
| Top bar | Header / App bar / Top nav | Navigation bar / Toolbar | Top app bar | ○ | **"Navigation bar" is a trap term** — iOS: top navigation area; Android Material: bottom view switcher. Android's top bar is Top app bar (title + primary actions + navigation items). |
| Bottom tabs | Bottom navigation / Tab bar | Tab bar | Navigation bar / Bottom navigation | ◎ | iOS Tab bar = top-level section navigation; Android M3 Navigation bar = view switching on small screens. |
| Side nav | Sidebar / Side navigation | Sidebar / Split view | Navigation drawer / Navigation rail | ○ | iPad uses Sidebar; Android splits into drawer (hidden) vs rail (persistent). HIG Sidebar sits at the leading edge for top-level collections. |
| Drawer | Navigation drawer / Drawer menu | Sidebar / Sheet / custom Drawer | Navigation drawer | ○ | Standard on Android. On iOS, redesign as Sidebar or Sheet rather than a literal drawer. |
| Breadcrumb | Breadcrumb | Back button / Navigation stack | Up navigation / Back navigation | △ | Web shows hierarchy inline; mobile replaces it with back navigation. |
| Tabs | Tabs / Tablist / Tab panel | Segmented control / Tab view / Tab bar | Tabs | ○ | Web/Android content-switching tabs usually become a **Segmented control** on iOS. iOS Tab bar is top-level nav — do not conflate. |
| FAB | Floating action button | none standard / custom floating button | Floating action button / FAB | △ | Android: high-emphasis primary-action button. iOS has no standard FAB — move the action into the Toolbar / Navigation bar instead. |
| Select | Select / Dropdown / Listbox | Picker / Menu / Pop-up button | Exposed dropdown menu / Menu | ○ | Web `select` → iOS Picker, Android Exposed dropdown / Menu. |
| Checkbox | Checkbox | Checkbox / Toggle / Checkmark list | Checkbox | ○ | Standard multi-select on Web/Android. iOS: setting ON/OFF → Toggle; list multi-select → checkmark rows. |
| Radio button | Radio button / Radio group | Segmented control / Picker / Checkmark list | Radio button | △ | iOS rarely uses literal radio buttons — substitute Segmented control or Picker. |
| Switch | Switch / Toggle | Toggle / Switch | Switch | ◎ | Binary ON/OFF state. HIG Toggle represents two mutually exclusive states. |
| Stepper | Spinbutton / Number input stepper | Stepper | weak standard / custom stepper | △ | iOS has a Stepper. Material 3 lacks a dedicated one — usually number input + ± buttons. |
| Modal | Modal / Dialog | Sheet / Alert / Full-screen cover | Dialog / Modal bottom sheet | ○ | Decompose Web "modal" by purpose: iOS → Sheet/Alert/Cover; Android → Dialog/Bottom sheet. |
| Dialog | Dialog / Modal dialog | Alert / Sheet / Popover | Dialog / AlertDialog | ○ | APG: window layered over the main window. Material Dialogs = important prompts. |
| Action sheet | Action sheet / Bottom action menu | Action sheet / Sheet | Modal bottom sheet / Bottom sheet | ○ | iOS Action sheet presents multiple actions; Android maps to Bottom sheet. |
| Bottom sheet | Bottom sheet | Sheet / Action sheet | Bottom sheet / ModalBottomSheet | ○ | Standard on Android; on iOS convert to Sheet or Action sheet. |
| Popover | Popover / Floating panel | Popover | Dialog / DropdownMenu / Tooltip / custom | △ | Popover is natural on iPad. Android decomposes by purpose into Dialog / Menu / Tooltip. |
| Tooltip | Tooltip | Help text / Popover / Contextual hint | Tooltip | ○ | Explicit Tooltip exists on Web/Android. iPhone lacks persistent hover — use other affordances. |
| Toast | Toast / Snackbar | none standard / Inline message / custom Banner | Snackbar / Toast | △ | Snackbar is Material-standard. iOS has no HIG Toast — split by severity into inline message / Alert / notification. |
| Snackbar | Snackbar / Toast | none standard / custom Banner | Snackbar | △ | Material Snackbar: brief update at the bottom of the screen. |
| Card | Card | Card-style container / Grouped list / custom | Card | ○ | Material Card is standard. iOS uses "card" informally — decompose into List/Group/Sheet as actual components. |

## Top 5 Mistranslations

1. **"Navigation bar" diverges across OSes.** iOS: top area with back / title / actions. Android M3: bottom view-switching nav. Always say **Top app bar** for Android's top bar.
2. **Web/Android Tabs ≠ iOS Tab bar.** Tabs switch content within a screen; iOS Tab bar moves between top-level sections. For in-screen switching on iOS, reach for **Segmented control** first.
3. **Web "Modal" decomposes on iOS.** Critical confirmation → Alert; task/input → Sheet; auxiliary floating content → Popover. Specify the target surface explicitly in the blueprint.
4. **Do not force a FAB onto iOS.** Android's FAB is the standard primary-action pattern; iOS expresses the same action via Navigation bar / Toolbar / Tab bar actions or an in-screen button.
5. **Checkbox / Radio button rarely port literally to iOS.** ON/OFF → Switch/Toggle; small exclusive set → Segmented control; many-item multi-select → List + checkmarks. APG defines Checkbox, Radio group, and Switch as separate patterns.
