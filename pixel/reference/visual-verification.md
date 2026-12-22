# Visual Verification

**Purpose:** Playwright screenshot capture and mockup-vs-implementation comparison methodology.
**Read when:** You need to verify the visual fidelity of generated code against the original mockup.

## Contents
- Verification Workflow
- Playwright Screenshot Setup
- Comparison Strategy
- Difference Report Format
- Iteration Rules

---

## Verification Workflow

```
Generate Code → Serve Locally → Capture Screenshot → Compare with Mockup → Report Differences
     │                                                                           │
     │                              ┌──────────────┐                             │
     └──────────────────────────────│  Max 3 Loops  │─────────────────────────────┘
                                    └──────────────┘
```

### Prerequisites

- Node.js installed
- Playwright available (`npx playwright install chromium` if needed)
- Generated HTML file ready to serve

---

## Playwright Screenshot Setup

- Desktop `1440x900`, tablet `768x1024`, mobile `375x812`, all at `deviceScaleFactor: 2`.
- Wait for `networkidle` and `document.fonts.ready` before capture.
- Capture the full page for the overview and one element-level screenshot per section for component checks.

---

## Comparison Strategy

### Dual Approach: Programmatic + AI Vision

Use both programmatic pixel comparison and AI vision analysis for comprehensive verification.

#### 1. Programmatic Comparison (pixelmatch)

Generate a pixelmatch diff image with `threshold: 0.1`. Mockup and screenshot must have identical dimensions; resize the screenshot to the mockup first. Report `1 - mismatchedPixels / totalPixels` as the match ratio.

#### 2. AI Vision Comparison

Feed the diff image + originals to Claude Vision for semantic analysis:

```
以下の3つの画像を比較してください:
1枚目: オリジナルのモックアップ画像
2枚目: 実装から撮影したスクリーンショット
3枚目: pixelmatchで生成した差分画像（赤い部分が差異箇所）

以下の観点で差異を特定してください:
1. レイアウト（要素の配置、サイズ、間隔）
2. 色（背景色、テキスト色、アクセント色）
3. タイポグラフィ（フォントサイズ、ウェイト、行間）
4. コンポーネント（ボタン、カード、アイコンの形状）
5. 全体的な印象

差分画像の赤い部分に注目し、各差異にCSSの修正方法を具体的に提示してください。

各差異に優先度を付けてください:
- CRITICAL: 明らかに異なる（レイアウト崩れ、色違い）
- MODERATE: 目立つ差異（余白の違い、フォントサイズ）
- MINOR: 微細な差異（1-2pxの違い、わずかな色味差）

忠実度スコア（0-100%）を推定してください。
```

The diff image from pixelmatch gives the AI model precise pixel-level guidance on where to look, significantly improving fix accuracy.

### Comparison Dimensions

| Dimension | Weight | What to Check |
|-----------|--------|---------------|
| Layout | 30% | Element positions, sizes, alignment, grid structure |
| Color | 25% | Background, text, accent, border colors |
| Typography | 20% | Font sizes, weights, line heights, letter spacing |
| Spacing | 15% | Margins, paddings, gaps between elements |
| Components | 10% | Button shapes, border radius, shadows, icons |

### Scoring Guide

| Score | Interpretation | Action |
|-------|---------------|--------|
| 95-100% | Excellent fidelity | Deliver, note any MINOR differences |
| 90-94% | Good fidelity | Fix CRITICAL items if any, deliver |
| 80-89% | Acceptable with issues | One refinement iteration |
| 70-79% | Needs improvement | Two refinement iterations |
| <70% | Major rework needed | Re-analyze mockup, restart COMPOSE |

---

## Difference Report Format

### Template

```markdown
## Visual Comparison Report

### Overview
- **Mockup**: [mockup filename]
- **Screenshot**: [screenshot filename]
- **Viewport**: [width x height]
- **Fidelity Score**: [X%]
- **Iteration**: [1/3]

### Differences Found

#### CRITICAL
| # | Area | Expected | Actual | Fix |
|---|------|----------|--------|-----|
| 1 | Hero background | Dark gradient | Solid color | Add gradient CSS |

#### MODERATE
| # | Area | Expected | Actual | Fix |
|---|------|----------|--------|-----|
| 1 | Section heading | ~36px | 30px | Increase font-size to 2.25rem |

#### MINOR
| # | Area | Expected | Actual | Fix |
|---|------|----------|--------|-----|
| 1 | CTA border-radius | ~12px | 8px | Adjust to border-radius: 0.75rem |

### Score Breakdown
| Dimension | Score | Notes |
|-----------|-------|-------|
| Layout | 95% | Grid structure matches |
| Color | 85% | Background gradient missing |
| Typography | 90% | Heading size slightly off |
| Spacing | 92% | Minor padding differences |
| Components | 88% | Button radius differs |

### Recommended Action
[DELIVER / REFINE / REWORK]
```

---

## Iteration Rules

### Maximum 3 Iterations

| Iteration | Focus | Stop Condition |
|-----------|-------|----------------|
| 1 | Fix all CRITICAL differences | Score ≥ 90% or no CRITICAL items |
| 2 | Fix MODERATE differences | Score ≥ 95% or no MODERATE items |
| 3 | Fine-tune MINOR differences | Best achievable score |

### Iteration Protocol

1. **Before each iteration**: Re-read the difference report from the previous comparison.
2. **Apply targeted fixes**: Only modify CSS properties identified in the report.
3. **Re-capture screenshot**: Use the same viewport and settings.
4. **Re-compare**: Generate a new difference report.
5. **Stop criteria**: Score ≥ 90%, or 3 iterations completed, or no actionable improvements remain.

### Diminishing Returns Rule

If the score improvement between iterations is less than 2%, stop iterating and document remaining differences as known limitations.

### What NOT to Fix in Iterations

- Font family mismatches (LOW confidence — needs designer input)
- Content differences (placeholder text vs real text)
- Animation/interaction differences (not visible in screenshots)
- Exact image asset matching (use placeholders, note in report)

---

## Playwright toHaveScreenshot() Calibration

For projects with Playwright test infrastructure, use the built-in visual comparison API:

### Recommended Configuration

Three knobs: `threshold` for per-pixel color tolerance, `maxDiffPixelRatio` for fraction of pixels allowed to differ, and `maxDiffPixels` for an absolute cap on localised drift. Picking *one* of the latter two — not both — keeps signals interpretable. Always set `animations: 'disabled'`, `caret: 'hide'`, and `scale: 'device'`; mask timestamps, avatars, and iframes with `mask`.

### Calibration Cheatsheet

| Use case | `threshold` | `maxDiffPixelRatio` | `maxDiffPixels` | Notes |
|----------|-------------|----------------------|------------------|-------|
| Mockup-to-code precision | `0.10–0.15` | `0.001` | `50–100` | Default for Pixel agent; expect to regenerate baselines after Subgrid / type-scale changes |
| Marketing LP regression | `0.15–0.20` | `0.005` | `200–500` | Tolerates hero image and font-rendering drift |
| Cross-browser smoke | `0.20–0.25` | `0.01` | `500` | Each browser stores its own baseline directory — do not share baselines across engines |
| Data-rich dashboard | `0.20` | `0.002` | `200` (with masks) | Mask charts, timestamps, and live numbers; assert structure not content |

### Environment Consistency

Screenshots differ across OS/browser/font rendering. Best practices:
- Generate baselines in the **same environment** they will be compared against (the CI runner — not a local laptop). Same-environment baselining eliminates ~80% of false-positive failures.
- Use the official Playwright Docker image (`mcr.microsoft.com/playwright`) for CI; it pins the system font stack and rendering libraries Playwright was built against.
- Capture with `deviceScaleFactor: 2` (or rely on `scale: 'device'` in the config above) for retina-fidelity comparison.
- Wait for `await page.evaluate(() => document.fonts.ready)` before screenshotting; webfont swap is the single largest source of layout drift.
- Pin locale, timezone, and `prefers-reduced-motion` in `BrowserContext` options — otherwise CI vs local can disagree on number formatting, dates, and animation freezes.
- Hide cursors and scrollbars with `stylePath` injection rather than ad-hoc CSS in the page under test.

### Augmenting Programmatic VRT with AI Vision

`toHaveScreenshot` reliably catches **whether** pixels drifted; it does not explain **what** changed semantically. For mockup-fidelity work, layer an AI vision pass on top once the pixelmatch / Playwright diff has flagged a regression:

1. Capture mockup + current screenshot + diff PNG via the pipeline above.
2. Feed all three to Claude Vision with the "1枚目 / 2枚目 / 3枚目" prompt template from the previous section.
3. Ask the model to label each regression with the same CRITICAL / MODERATE / MINOR severity used in this skill.
4. Apply targeted CSS fixes, then re-run `toHaveScreenshot` to re-baseline.
