# Session Analysis Methods

Methods and best practices for session replay analysis.

## Tool Selection

Session-replay vendors overlap heavily and change fast. Pick by constraint, then verify the feature in the vendor's current documentation:

| Constraint | Candidates |
|------------|------------|
| Enterprise behavioral analytics, warehouse export | FullStory |
| Friction tied to console / network / stack trace; MCP access to sessions | LogRocket |
| No dev setup, surveys and feedback widgets | Hotjar |
| Non-technical analyst, free-text query over sessions | Mouseflow |
| Self-host or data residency, integrated A/B analysis | PostHog, OpenReplay |
| Mobile-first | UXCam, Smartlook, Sentry, New Relic, Microsoft Clarity |
| No budget | Microsoft Clarity |

### Capability Rules

- **AI session summaries and proactive agents** are a first-pass filter, never the ground truth for a finding. Verify every proactive signal against raw replays before actioning.
- **Auto-masking**: verify the masking config before shipping. Masking that fires after the keystroke leaves the DOM is not GDPR-safe.
- **Natural-language query** needs an explicit hypothesis statement first, to avoid chasing AI-suggested patterns that are statistical noise.
- **Mobile replay**: prefer wireframe rendering to limit CPU / battery impact.

---

## Analysis Types

| Type | Scope | Trigger or questions |
|------|-------|----------------------|
| Flow Analysis | One user journey | Drop-off points, actual vs expected paths, completion rate, time to complete |
| Segment Comparison | Device, user type, Field persona, source | Pattern, success-rate, and friction differences |
| Problem Investigation | Known issue | `metric_drop`, `user_complaint`, `echo_prediction` → isolate sessions, find the common pattern, root cause, quantify impact |
| Anomaly Detection | Unusual behavior | Positive, negative, or neutral deviation from baseline |

Definitions: a **loop** is a return to the same page 2+ times within 60s; a **dead end** is a high exit rate from a non-terminal page.

Workflow: scope → collect (check data quality, note limitations) → extract patterns → gather evidence (representative sessions, cross-validation) → synthesize hypotheses, priorities, and handoffs.

---

## Statistical Considerations

### Sample Size Guidelines

| Analysis Type | Minimum Sessions | Recommended |
|---------------|------------------|-------------|
| Flow completion | 100 | 500+ |
| Segment comparison | 50 per segment | 200+ per segment |
| Anomaly detection | 1000 baseline | 5000+ |
| Problem investigation | 30 affected | 100+ |

### Confidence Levels

```yaml
CONFIDENCE_THRESHOLDS:
  high_confidence:
    sample_size: ">500 sessions"
    pattern_frequency: ">30% of sessions"
    statistical_significance: "p < 0.05"

  medium_confidence:
    sample_size: "100-500 sessions"
    pattern_frequency: "15-30% of sessions"
    note: "Directionally useful, verify with more data"

  low_confidence:
    sample_size: "<100 sessions"
    pattern_frequency: "<15% of sessions"
    note: "Hypothesis only, needs validation"
```

---

## Privacy Best Practices

### Must Do

- Anonymize all session identifiers
- Mask PII in replays (emails, names, addresses)
- Respect user consent preferences
- Apply data retention limits
- Aggregate before sharing

### Never Do

- Store raw PII in analysis outputs
- Share individual session recordings externally
- Analyze without proper consent
- Keep data longer than policy allows
- Identify specific individuals

### Anonymization Template

```yaml
SESSION_REFERENCE:
  # Instead of user ID
  reference: "Session #A7B3C (Mobile, New User, US)"

  # Instead of exact timestamps
  timing: "Morning session, 12 minutes total"

  # Instead of specific location
  context: "Entered from product page, exited at payment"
```

---

## Privacy Basis and PLG Activation Detail (SKILL.md excerpt)

- Require a legitimate legal basis (GDPR Articles 5–6) before processing session data — consent is the standard basis; data controllers must present cookie notices, privacy notices, and obtain explicit consent before recording (Source: countly.com).

- Protect user privacy: mask PII by default, whitelist explicitly, require DPA for third-party session replay data; never expose PII in reports. Prefer **client-side redaction before data leaves the browser** (Session Replay SDK pattern: redact all HTML text nodes and images pre-transmission) — this is both a privacy-by-default control and a legal safe harbor (see CIPA "in-transit" discussion in Never) (Source: docs.sentry.io/security-legal-pii, pendo.io support).

- Recognize Global Privacy Control (GPC) signals. US state privacy laws (including expansions beyond CA) mandate automated GPC signal recognition and data minimization — exclude GPC-positive sessions from replay recording at the SDK layer, not post-ingest (Source: secureprivacy.ai — Privacy Laws 2026).

- Monitor the EU Digital Omnibus proposal on GDPR / ePrivacy (not adopted; Council position agreed 2026-10-21, [legislative train](https://www.europarl.europa.eu/legislative-train/spotlight-JD26/file-digital-package)): proposed GDPR Article 88a would require explicit consent for session replay data stored or accessed on terminal equipment (moving consent basis from ePrivacy Directive to GDPR); new requirement for single-click cookie refusal and machine-readable preference signalling via browsers/OS. For new implementations, design consent flows compliant with this stricter baseline now (Source: [Kennedys, 2026](https://www.kennedyslaw.com/en/thought-leadership/article/2026/the-2025-european-commission-eu-digital-omnibus-package-the-e-privacy-directive)).

- For PLG (Product-Led Growth) activation analysis, segment new user sessions into pre-activation and post-activation cohorts based on defined activation milestones (e.g., first value delivery, key feature usage). Extract the behavioral patterns that differentiate users who reach the "Aha Moment" from those who drop off. Key analysis dimensions: (1) Time-to-activation (median and distribution), (2) Navigation paths of activated vs. churned users, (3) Feature discovery sequence leading to activation, (4) Friction points in the activation funnel (frustration signals concentrated in specific steps). When activation milestones are not pre-defined, propose candidate milestones based on behavioral clustering (usage frequency inflection points, session depth increases). Coordinate with Pulse (via TRACE_TO_PULSE) for activation rate metrics and with Voice (via TRACE_TO_VOICE) for targeted micro-survey placement at detected friction points.
