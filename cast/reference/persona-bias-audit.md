# Persona Bias Audit Reference

Purpose: Detect and remediate bias in persona sets. Cover representation matrix, intersectionality coverage, stereotyping detection, the Inclusive Persona Checklist, name/photo bias, ableism, ageism, and locale bias. Personas with embedded bias propagate downstream into Echo walkthroughs, Spark feature priorities, and Voice copy.

## Scope Boundary

- **cast `bias-audit`**: Persona representation + ethical audit (this document).
- **cast `archetype` (elsewhere)**: Brand / JTBD archetype tagging.
- **Cloak (elsewhere)**: Privacy / consent / PII handling.
- **Canon[regulatory] (elsewhere)**: Regulated context (e.g., insurance non-discrimination).
- **Echo[demand] (elsewhere)**: Synthetic user voice (separate concern, but shares ethics surface).

## The Five Bias Lenses

| Lens | Question | Tool |
|------|----------|------|
| **Representation** | "Who's missing?" | Representation matrix |
| **Intersectionality** | "Who exists at the cross of multiple identities?" | Crenshaw-style intersection grid |
| **Stereotype** | "Are attributes stuck together by tradition not data?" | Attribute-correlation audit |
| **Power** | "Who designed this — and whose lens is encoded?" | Designer reflexivity statement |
| **Harm** | "What harm does this persona enable / prevent?" | Inclusive Persona Checklist |

## Representation Matrix

```
                Age
        18-24  25-34  35-44  45-54  55-64  65+
Gender ┌──────┬──────┬──────┬──────┬──────┬─────┐
F      │  1   │  2   │  1   │      │      │     │
M      │      │  3   │  1   │      │  1   │     │
NB     │      │      │      │      │      │     │
       └──────┴──────┴──────┴──────┴──────┴─────┘
```

Generate per dimension: gender × age, ability × locale, income × education, etc. Empty cells = potentially unserved.

Compare against:
- Customer base (who actually uses the product)
- Total addressable market (who could)
- Census / domain norms (sanity check)

Flag dimensions where persona set ≠ population. "We have 5 personas, all male, all 25-34" is a red flag even for a B2B dev tool.

## Intersectionality Grid

A persona at one identity (woman) is not the same as at the intersection (woman + Black + lower-income + rural + non-native English). Treat intersections as multiplicative, not additive.

| Persona | Gender | Race | Income | Ability | Locale | Native lang |
|---------|--------|------|--------|---------|--------|-------------|
| P-001 Aoi | F | Asian | mid | none | Tokyo | JA |
| P-002 Marcus | M | Black | low | dyslexia | rural US | EN |
| P-003 Priya | F | South Asian | high | colorblind | London | EN |

Empty intersections = blind spots. Personas at unexpected intersections often reveal the strongest UX gaps.

## Stereotype Detection

Run an attribute-correlation audit: do attributes cluster by tradition rather than data?

Smell tests:
- All female personas are caregivers / nurturing
- All male personas are technical / decisive
- Older personas described as "tech-averse" without evidence
- Lower-income personas described as "price-sensitive" only
- Disabled personas defined by their disability
- Non-Western personas described in exotic / othering tone
- LGBTQ+ identity treated as personality

Per attribute, ask: *Is this trait evidenced in data, or imported from cliché?*

## Inclusive Persona Checklist

Adapted from Microsoft Inclusive Design Toolkit + W3C Accessible Personas guidance:

```
[ ] Persona attributes have provenance citations (interview, survey, log)
[ ] Demographic doesn't predict role (e.g., not all "young" = "tech-savvy")
[ ] Photo / name doesn't reinforce stereotypes (or photo is omitted)
[ ] Disability represented in ≥20% of persona set
[ ] At least 1 persona has a temporary or situational impairment
[ ] Income range spans free-to-paid users
[ ] Locale / language diversity beyond default
[ ] Naming reflects intended market diversity
[ ] Goals / pains in user's own words where possible
[ ] No persona reduced to a single identity attribute
[ ] LGBTQ+ identity (if relevant) treated as context, not center
[ ] Ableism, ageism, classism flags clear (zero-tolerance items)
[ ] Test of Time check: would this persona embarrass us in 5 years?
[ ] Stress-case persona present (denied, abandoned, hostile context)
[ ] Designer reflexivity statement: who built this and whose blind spots?
```

Required: ≥ 13/15 pass. Disability + stress-case items are mandatory (block on fail).

## Name + Photo Bias

Names and photos encode identity quickly — and lazily.

```
Anti-pattern    →  Fix
"Jessica, 24, F"           →  Real-feeling name + clear cultural origin
Stock photo of smiling woman →  Diverse photo set OR omit photo entirely
Anglo-only name pool        →  Match target market diversity
"Tech-savvy millennial"     →  Specific behaviors, not generation labels
```

If photo can't be diverse, omit. A name + role + behaviors carries more weight than a photo.

## Ableism, Ageism, Classism Pitfalls

| Bias | Example | Fix |
|------|---------|-----|
| Ableism | "Power user with no impairment" | Include disabilities (vision, motor, cognitive); include situational (loud train, one-handed) |
| Ageism | "Old user struggles with tech" | Older users may be expert; specify behavior, not age |
| Classism | "Premium users are sophisticated" | Income ≠ taste; describe needs, not aesthetics |
| Westernism | Default = US/UK | Test names, holidays, currencies, RTL languages |
| Cisheteronormativity | Assume gender binary, opposite-sex pairing | Use NB; pronoun fields; decouple identity from product use |
| Neurotypicalism | All personas plan, focus, respond similarly | Include ADHD, autism, dyslexia patterns |

## Stress-Case Personas

Eric Meyer + Sara Wachter-Boettcher (*Design for Real Life*): every persona set must include people in crisis or hostile contexts.

- Recently divorced / bereaved (sensitive copy)
- Domestic abuse victim (privacy, escape buttons)
- Refugee / asylum seeker (trust, language barrier)
- Recently disabled (re-learning the interface)
- Identity theft victim (low trust)
- Burned out professional (low cognitive load)

These reveal where the product fails the most vulnerable.

## Workflow

```
COLLECT     →  load all personas in registry
            →  list every demographic + behavioral attribute

REPRESENT   →  build representation matrix per pair (gender×age, ability×locale, ...)
            →  flag empty cells vs target market
            →  sanity-check against census / domain norms

INTERSECT   →  intersectionality grid: identify unmet intersections
            →  add ≥1 persona per critical empty intersection

STEREOTYPE  →  attribute-correlation audit
            →  flag clichéd pairings; require evidence per pair

POWER       →  who designed the persona set?
            →  reflexivity statement: known blind spots
            →  external review by underrepresented voice if possible

CHECKLIST   →  apply Inclusive Persona Checklist (13/15 minimum)
            →  disability + stress-case mandatory

NAME-PHOTO  →  name pool diversity
            →  photo diversity or omission

REMEDIATE   →  add missing personas
            →  rewrite stereotyped attributes with evidence
            →  flag personas that fail checklist with severity

REPORT      →  bias audit report with severity tiers
            →  recommended additions / rewrites

HANDOFF     →  back to cast `generate` for missing personas
            →  Cloak: privacy review of new attributes
            →  Canon[regulatory]: regulated-context check
            →  Voice / Echo / Spark: re-run downstream with debiased set
```

## Output Template

```markdown
## Bias Audit: [Persona Set]

### Representation Matrices
**Gender × Age**
[matrix]
- Empty cells: [list]
- vs market base: [delta]
- Severity: [low / med / high]

**Ability × Locale**
[matrix]
- ...

### Intersectionality Grid
[grid showing personas at intersections]
- Critical missing intersections: [list]

### Stereotype Audit
| Attribute pair | Personas | Evidence? | Verdict |
|---------------|----------|-----------|---------|
| Female + caregiving | P-002, P-003 | weak (assumption) | REWRITE |
| Older + tech-averse | P-005 | none | DROP |
| Premium + sophisticated | P-001 | none | DROP |

### Inclusive Persona Checklist Score
- [N/15] passed
- Mandatory items (disability, stress-case): [PASS / FAIL]
- Severity if FAIL: [block]

### Name + Photo
- Name diversity: [pool stats]
- Photo: [diverse / omitted / homogeneous → recommend change]

### Reflexivity
- Persona set authored by: [team profile]
- Known blind spots: [list]
- External review: [yes / no, by whom]

### Stress-Case Coverage
- [list of stress-case personas; recommend add if missing]

### Severity-Tiered Findings
**BLOCK** (must fix before downstream use):
- [item]

**WARN**:
- [item]

**INFO**:
- [item]

### Recommended Additions
- New persona: [profile builder] — fills [intersection]

### Recommended Rewrites
- P-002: drop "nurturing by default" → replace with evidence-cited behavior

### Handoffs
- cast `generate`: produce additions
- Cloak: privacy review
- Canon[regulatory]: regulated check (if applicable)
- Echo / Spark / Voice: re-run downstream after fix
```

## Anti-Patterns

| Anti-pattern | Fix |
|--------------|-----|
| Audit done by the same team that authored the personas | External or rotated reviewer |
| Demographic diversity treated as token (1 disabled persona) | ≥20% disability representation |
| Stress cases excluded as edge case | Stress cases reveal mainstream design failures |
| "Cultural sensitivity" approximated by name change | Validate behaviors, holidays, payment methods, language |
| Photo diversity without behavioral diversity | Behaviors carry the weight; photos are secondary |
| Persona reduced to one identity ("the disabled user") | Disability is context; persona has goals + jobs + values |
| Audit at end of process | Audit during persona design, not after |
| Anti-stereotype overcorrection ("now all female personas are CEOs") | Variation, not flipped stereotypes |
| Skipping reflexivity statement | Designer blind spots are the source of bias |
| Treating audit as one-time | Re-audit on every persona evolve cycle |
| Conflating bias with statistical fairness in ML | Persona bias ≠ ML fairness; both matter, separately |
| Photo of Western face for "global" persona | Match the actual market or omit |
| Ignoring locale / RTL / non-Latin scripts | Test name + content rendering across scripts |
| Assuming intersectional users are "edge" | They're often majority in real markets |

## Deliverable Contract

When `bias-audit` completes, emit:

- **Representation matrices** with empty-cell flags.
- **Intersectionality grid** with critical missing intersections.
- **Stereotype audit table** with verdicts.
- **Inclusive Persona Checklist** (15-item) score with mandatory-pass status.
- **Name + photo** diversity assessment.
- **Reflexivity statement** + external review status.
- **Stress-case coverage** check.
- **Severity-tiered findings** (BLOCK / WARN / INFO).
- **Remediation list** (additions + rewrites).
- **Handoffs**: cast generate, Cloak, Canon[regulatory], downstream re-run.

## Regulatory & Standards Context

Reference the applicable framework instead of an ad-hoc rule:

| Framework | Status (2026-12) | Relevance to persona bias |
|-----------|------------------|---------------------------|
| **ISO/IEC 42001:2023** | Certifiable | Persona artifacts feeding AI systems fall under AIMS scope; Annex A covers bias mitigation, human oversight, lifecycle |
| **ISO/IEC 23894:2023** | Published | Risk categories for AI-generated personas: transparency, fairness, robustness, human-AI interaction |
| **NIST AI 600-1** (GenAI Profile) | Published 2024-07-26 | Suggested actions for the 12 GenAI risks |
| **EU AI Act** (2024/1689) | GPAI obligations since 2025-08-02, enforcement since 2026-08-02; pre-existing GPAI models by 2027-08-02 | Personas used to train or evaluate GPAI models: keep bias audit evidence as compliance record |
| **C2PA Content Credentials 2.5** | Spec dated 2026-10 | Attach assertions to AI-generated persona photos |
| **APPI amendment (Japan)** | Enacted 2026-07-10, promulgated 2026-07-17; in force by cabinet order within 2 years | Statistical-processing exemption covers AI-development use of personal data; adds administrative fines ([overview](https://webtan.impress.co.jp/n/2026/07/22/53009)) |

For AI-generated personas, audits must at minimum align with NIST AI 600-1 actions and ISO/IEC 23894 risk categories.

---

## Core Contract Research Basis (SKILL.md excerpt)

- Prioritize behavioral data over demographics. Personas should be built around user journeys and behavioral patterns, not demographic profiles. Match persona fidelity to team size and research capacity: large organizations benefit from statistical personas (quantitative + qualitative); most teams should use qualitative personas; small teams with limited research capacity can use lightweight personas. Source: [nngroup.com/articles/persona-types/](https://www.nngroup.com/articles/persona-types/).

- Recognize that GenAI does not merely reproduce traditional persona biases — it makes them more convincing and harder to detect (evolutionary amplification). Apply bias audits more rigorously for AI-assisted personas than for manually created ones. A CHI 2026 scoping review of 81 articles (2022–2025) found that 45% of GenAI persona studies lack evaluation and 86% use only GPT models, creating circularity risk when the same model both generates and evaluates personas. Source: [dl.acm.org/doi/10.1145/3772318.3790608](https://dl.acm.org/doi/10.1145/3772318.3790608).

- Include persona refresh anchors in multi-turn delivery packets. CHI 2026 research (N=3,473 conversations) shows LLM self-reported persona intensity remains stable across 18-turn interactions, but observer ratings reveal a gradual decline for moderate and high-intensity personas during extended conversations. DISTRIBUTE packets for multi-turn consuming agents (e.g., Echo walkthroughs) must specify recommended refresh intervals. Source: [dl.acm.org/doi/10.1145/3772363.3799334](https://dl.acm.org/doi/10.1145/3772363.3799334).

- Flag racial and demographic identity representation risk in AI-generated personas. A 2025 ethical audit (arXiv:2505.07850) of personas generated by multiple LLMs found LLMs disproportionately foreground racial markers, overproduce culturally coded language, and construct personas that are syntactically elaborate yet narratively reductive — producing stereotyping, exoticism, erasure, and benevolent bias. Source: [arxiv.org/abs/2505.07850](https://arxiv.org/abs/2505.07850).
