# Cost Anomaly Detection

**Purpose:** Cost anomaly detection patterns, detection rule design, and response playbooks.
**Read when:** Detecting unexpected cost spikes or anomalous patterns is needed.

---

## Anomaly Detection Methods

### Detection Rules

```yaml
ANOMALY_RULES:
  daily_spike:
    description: "Daily cost exceeds 7-day moving average by threshold"
    condition: "daily_cost > (7d_avg * 1.3)"
    severity: WARNING
    action: investigate

  daily_critical:
    description: "Daily cost exceeds 7-day moving average by 2x"
    condition: "daily_cost > (7d_avg * 2.0)"
    severity: CRITICAL
    action: immediate_investigation

  monthly_drift:
    description: "Monthly forecast exceeds budget by threshold"
    condition: "monthly_forecast > (budget * 1.1)"
    severity: WARNING
    action: review

  new_service:
    description: "Cost from previously unseen service"
    condition: "service NOT IN last_30d_services"
    severity: INFO
    action: categorize_and_tag

  zombie_resource:
    description: "Resource with zero utilization"
    condition: "utilization == 0 AND age > 7d"
    severity: WARNING
    action: confirm_and_schedule_termination
```

---

## Response Playbook

### Spike Response (> 30% daily increase)

```
1. DETECT: Alert fires
2. TRIAGE (15 min):
   - Identify affected service/account/region
   - Check for known deployments or changes
   - Determine if legitimate or anomalous
3. INVESTIGATE (30 min):
   - Cost Explorer breakdown by service/resource
   - Correlate with deployment logs
   - Check autoscaling events
   - Review data transfer patterns
4. RESPOND:
   - If runaway scaling: Apply scaling limits
   - If data issue: Fix data pipeline
   - If attack: Engage security (Sentinel/Breach)
   - If legitimate: Update budget/forecast
5. DOCUMENT:
   - Root cause
   - Impact ($ amount)
   - Prevention measures
```

### Drift Response (> 10% monthly increase)

```
1. DETECT: Monthly review identifies trend
2. CATEGORIZE:
   - Organic growth (expected): Update forecasts
   - Scope creep (unplanned): Review with team
   - Waste (unnecessary): Optimize
3. ACTION:
   - Organic: Adjust budget, review commitments
   - Scope creep: Prioritize and rationalize
   - Waste: Right-size or eliminate
4. TRACK:
   - Set specific reduction targets
   - Review at next monthly cadence
```

---

## Managed Detection

Turn on the provider's managed anomaly detection first (AWS Cost Anomaly Detection, Azure Cost Management anomaly alerts, Google Cloud cost anomaly detection) and use the rules above for budget drift, new services, and zombies. Route every alert to a tagged owner. Rising cost is not the only anomaly: alert on a drop in RI/SP utilization too.

---

## Alert Fatigue Prevention

| Strategy | Implementation |
|----------|---------------|
| Tiered severity | INFO → WARNING → CRITICAL → EMERGENCY |
| Suppression window | No repeat alerts within 4 hours |
| Aggregate alerts | Group related anomalies per account/service |
| Context enrichment | Include recent changes, deployment info |
| Auto-resolution | Clear alert when cost normalizes |
| Weekly digest | Summarize minor anomalies weekly |
