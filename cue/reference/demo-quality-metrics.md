# Perceptual Quality Metrics

Purpose: Numerically verify demo video quality with VMAF, PSNR, SSIM, and LUFS before shipping. Used by the `quality` recipe and the `/97` scorecard's perceptual section.

## When to Read

- Running the `quality` recipe explicitly.
- Pre-delivery: verifying VMAF / PSNR / SSIM before declaring a demo shippable.
- CI: integrating perceptual quality into the demo pipeline.
- Reshoot decisions: "is this video objectively below ship threshold?"

---

## Why Perceptual Metrics Matter

Subjective playback checks miss artifacts that **viewers will see** on different devices:
- Banding on dark gradients (mobile OLED amplifies).
- Macroblocking during high-motion B-roll.
- Audio loudness inconsistency across platforms (Web -16, YouTube / LinkedIn -14).

VMAF (Netflix's metric) and SSIM correlate with human perception far better than visual eyeballing. PSNR adds a raw signal floor. Numeric thresholds turn "looks fine" into "ships."

---

## Targets (1080p baseline)

| Metric | Floor | Target | Ship Gate | Notes |
|--------|-------|--------|-----------|-------|
| **VMAF** | ≥ 75 | ≥ 90 | ≥ 90 | Below 75 = reshoot or re-encode |
| **PSNR** | ≥ 35 dB | ≥ 40 dB | ≥ 40 dB | Below 35 = high noise/macroblocking |
| **SSIM** | ≥ 0.92 | ≥ 0.95 | ≥ 0.95 | Structural similarity |
| **LUFS (integrated)** | -23 to -12 | -14 (YT/LI) or -16 (Web) | within ±1 of target | True Peak ≤ -1 dBTP |
| **TP (True Peak)** | ≤ 0 dBTP | ≤ -1 dBTP | ≤ -1 dBTP | Prevents clipping on transcode |

At 4K, expect ~3–5 VMAF points lower for the same encode settings — adjust ship gate to ≥ 87.

---

## Computing VMAF / PSNR / SSIM

Use [ffmpeg-quality-metrics](https://github.com/slhck/ffmpeg-quality-metrics) — a Python CLI wrapping ffmpeg's libvmaf.

### Single-File Score vs Lossless Reference

Score the encoded file against the lossless master with `ffmpeg-quality-metrics <encoded> <master> --metrics vmaf psnr ssim` (needs an ffmpeg build with `libvmaf`). With no lossless master, encode a reference at `libx264 -preset veryslow -crf 14` and compare against that.

In CI, fail the job when any clip is below VMAF 90 / PSNR 40 / SSIM 0.95.

---

## LUFS Verification

Measure with ffmpeg `loudnorm` in analysis mode (`print_format=json`), then apply a two-pass `loudnorm` with the measured values.

For demos with narration: **-14 LUFS** on YouTube / LinkedIn, **-16 LUFS** on Web / Vimeo, **-23 LUFS** on broadcast.

---

## Reshoot Decision Logic

```
IF VMAF < 75 OR PSNR < 35 OR SSIM < 0.92:
    → RESHOOT (likely capture-side problem: low bitrate, dropped frames, viewport scaling)
ELIF VMAF < 90:
    → RE-ENCODE (try VP9 → AV1 or lower CRF; don't reshoot)
ELIF LUFS outside target ±1:
    → RE-MASTER AUDIO (apply loudnorm; don't reshoot)
ELSE:
    → SHIP
```

---

## Capture-Side Quality Tips (prevent low scores upstream)

| Cause | Symptom | Fix |
|-------|---------|-----|
| `video.size` omitted | Output downsized to 800×800, low VMAF | Always pass `size` explicitly |
| 25 fps default + high-motion content | Choppy, low SSIM | Disable motion-heavy intros, or upgrade to AV1 |
| `slowMo` too aggressive | Long stalls; loudnorm reads silence as LUFS hit | Use `waitForTimeout` for pacing instead of `slowMo` |
| CI headless rendering | Font anti-aliasing differs from headed | Run demos headed where possible; pin Chrome for Testing build |
| Long single-page session | Bitrate falls as file grows | Use `page.screencast.start/stop` per chapter |

---

## Audio Quality (paired with LUFS)

| Issue | Tool | Fix |
|-------|------|-----|
| Sibilance ("s", "sh") in TTS | ffmpeg deesser, iZotope RX, Fabfilter Pro-DS | De-ess at -6 dB threshold |
| Narration drowns under BGM | ffmpeg sidechain | Duck BGM -18 dB during narration |
| Inconsistent volume across clips | loudnorm two-pass | Normalize all clips before mixing |
| BGM not commercially licensed | Switch to ElevenLabs Music or Suno Pro+ | Day-1 commercial use both providers |

---

## Cross-References

- LUFS deeper dive → `demo-voiceover-design.md → LUFS for Video`.
- WCAG audio description → `demo-captions-design.md → WCAG Compliance`.
- Reshoot vs re-encode anti-patterns → `demo-scenario-guidelines.md → Scenario Anti-Patterns`.
- Scorecard mapping → `demo-checklist.md → Quality Scorecard (/97)` (rows Q1, Q2, Q3).
