# SVG Optimization

Purpose: Ink's SVGO configuration, precision limits, sprite-versus-inline decision, and completion contract. Generic SVG cleanup steps are model-known.

## Scope Boundary

- IN scope: SVGO config, decimal precision, path simplification, transform flatten, ID minification, sprite-vs-inline trade-off, build-time pipeline integration.
- OUT of scope: a11y annotation (`a11y`), animation (`animate`), theming via `currentColor` (`theme`), icon system grid (`system`), pictogram standards (`pictogram`).

## SVGO v4 Delta

[SVGO v4](https://svgo.dev/docs/migrations/migration-from-v3-to-v4/) requires Node.js >= 16 and changes the defaults:

- `removeViewBox` and `removeTitle` are no longer in `preset-default`. On v3 they are, so set both to `false` there. An override for a plugin that is not in the preset is unnecessary on v4.
- `removeScriptElement` was renamed to `removeScripts` and also removes event handlers and script URIs.
- The public API has named exports only.

```js
export default {
  multipass: true,
  floatPrecision: 2,
  plugins: [
    {
      name: 'preset-default',
      params: { overrides: { cleanupIds: { minify: true } } },
    },
    'prefixIds',
    {
      name: 'removeAttrs',
      params: { attrs: ['data-name', 'inkscape:.*', 'sodipodi:.*'] },
    },
    'removeDimensions',
  ],
};
```

`prefixIds` prefixes with the file name by default, so minified IDs from two inlined icons do not collide. A constant prefix would bring the collision back.

Never remove `viewBox`, a used `<title>` or `<desc>`, or `aria-*`. `cleanupIds` breaks IDs referenced from outside the file, such as sprite symbols and `aria-labelledby` targets; exclude those files or preserve the IDs. Do not run default plugins on animated SVG without checking the animation afterwards.

## Decimal Precision

| Asset | `floatPrecision` |
|-------|------------------|
| Icons | `2` |
| Illustrations with smooth curves | `3` |
| `0` or `1` | Not allowed: visible jaggedness or broken paths |

## Sprite vs Inline

| Count of icons | Reuse pattern | Recommendation |
|----------------|---------------|----------------|
| 1–5 unique | Used once each | Inline `<svg>` |
| 6–20 unique | Mixed reuse | Inline if part of components; sprite for global icons |
| 20+ unique | High reuse | Sprite (`<symbol>` + `<use>`) |
| Per-app system | All used everywhere | Sprite + Component-wrapped `<Icon>` |

In a component app with a build step, tree-shaken inline components often beat a sprite; compare the shipped bytes.

Sprite traps:

- `<use>` content sits in a shadow tree: outside selectors cannot style its paths. Pass color through `currentColor` or custom properties.
- Browsers do not load an external `<use>` sprite from another origin. Serve it same-origin, or fetch and inline it.
- Give the sprite a content hash and long cache headers; without the hash, stale icons survive a deploy.

## Targets

| Metric | Target |
|--------|--------|
| File size | ≤ 4 KB (icon) / ≤ 8 KB (illustration) / ≤ 200 B per symbol in sprite |
| Decimal precision | 2 (icons) / 3 (illustrations) |
| viewBox preserved | yes |
| `currentColor` used | yes (themed icons) |

An SVG still above 30 KB after SVGO usually embeds a raster `<image>`; remove or split it.

## Output Template

```yaml
svg_optimization:
  baseline_kb_total: 320
  optimized_kb_total: 38
  reduction_pct: 88
  config:
    multipass: true
    float_precision: 2
    preserve_view_box: yes
    cleanup_ids: minify_with_prefix
    remove_attrs: [data-name, inkscape:.*, sodipodi:.*]
  delivery: sprite + inline_fallback
  per_icon_target_bytes: 200_to_600
  build_pipeline:
    tool: vite_plugin_svgo
    ci_check: file_size_under_4kb_per_icon
  cache:
    hash_versioned: yes
    cache_control: max-age=31536000
  visual_qa:
    sampled_pct: 10
    sizes_tested: [16, 24, 48]
    fidelity: PASS
```

## Deliverable Contract

An SVG optimization plan is complete when:

- Baseline + post-optimization sizes recorded.
- SVGO config committed to repo.
- Decimal precision set per asset class.
- viewBox preserved on all assets.
- Sprite-vs-inline decision made.
- Build pipeline integrates SVGO.
- CI check enforces per-icon size cap.
- Cache headers + version hash for sprite.
- Visual QA sampled (10% of the set) at 16 / 24 / 48 px.
