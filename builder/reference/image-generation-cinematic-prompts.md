# Cinematic Prompting

Purpose: Turn a brief into a cinematographic prompt and verify the result. Shot types, lenses, lighting setups, film stocks, composition rules, and director styles are model-known vocabulary; this file holds the construction order, the limits, and the acceptance criteria.

## Scope Boundary

- IN scope: shot-type vocabulary, camera / lens specification, lighting setups, depth of field, film stock and color science, composition rules, prompt-construction patterns, intent verification.
- OUT of scope: text-to-image API integration (`image`), seed-locked variation (`image-batch`), style-transfer / character consistency (`image-style`), upscaling / inpainting (`image-postprocess`), provenance / disclosure (`image-provenance`), content policy (`image-policy`).

## Prompt Construction Order

Subject → Style → Composition → Technical, one line each:

```
[Subject + action + emotion],
[Shot type] [Camera angle],
[Camera / lens / aperture],
[Lighting],
[Film stock / color grade],
[Composition rule + framing detail],
[Style reference if any],
[Aspect ratio / quality]
```

## Rules

- Name a value on every axis. An unnamed axis falls back to the model default: centered framing, bland grade, square ratio.
- Ask for depth of field through an aperture (`f/1.8`), not the word "bokeh".
- Use at most 2 style references. More references cancel each other out.
- Match lens to subject and film stock to era; conflicting cues produce incoherent output.
- Pick one medium: photo, painting, or 3D.
- Leave out "beautiful", "stunning", "8K", "masterpiece", and "hyperdetailed"; they carry no direction.
- When a face matters, state age and expression, or faces converge to one look.

## Verification Criteria

After generation, check intent match:

| Criterion | Check |
|-----------|-------|
| Shot type matches | EWS prompt produced EWS, not CU |
| Lens / aperture honored | Shallow DoF if requested f/1.8 |
| Lighting setup recognizable | Rembrandt triangle visible |
| Color grade / film stock | Specific look present |
| Composition rule honored | Rule of thirds / centered as specified |
| Style reference recognizable | Requested character preserved |
| Aspect ratio correct | 16:9, 2.39:1, 1:1, 4:5 etc. |

If 3+ criteria fail, restructure the prompt rather than re-roll seeds.

## Output Template

```yaml
cinematic_prompt:
  subject: "Tired barista mid-yawn behind counter"
  shot_type: medium_close_up
  camera_angle: slight_low
  camera: 35mm_full_frame
  lens: 35mm
  aperture: f/2
  depth_of_field: shallow
  lighting:
    key: window_light_camera_right
    practical: warm_tungsten_in_frame
    setup: motivated_natural
  color_grade: cinestill_800t_with_halation
  composition:
    rule: rule_of_thirds
    negative_space_at: right
  style_reference: roger_deakins
  aspect_ratio: 16:9
  prompt_text: |
    Tired barista mid-yawn behind counter,
    medium close-up at slight low angle,
    35mm full-frame at f/2 with shallow depth of field,
    window light from camera-right with warm tungsten practical,
    Cinestill 800T color grade with halation,
    rule-of-thirds composition with negative space right,
    Roger Deakins cinematography style,
    16:9 cinematic widescreen.
  verification:
    shot_type_match: PASS
    aperture_honored: PASS
    lighting_recognizable: PASS
    color_grade: PASS
    composition: PASS
    style_reference: PASS
    aspect_ratio: PASS
```

## Deliverable Contract

A cinematic prompt design is complete when every field of the output template above is filled, the style references number 2 or fewer, the prompt text follows the construction order, and the 7 verification criteria were checked after generation.
