# Alerts & Anomaly Detection

## Detection Library Choice

| Library | Status | Use case | Note |
|---------|--------|----------|------|
| **Meta Prophet** | Open source; **maintenance-only mode** since 2024 (no new features, only critical bug fixes from Meta). Still usable for daily/weekly seasonality. | Baseline + trend + seasonality decomposition for daily metrics | Does **not** include built-in anomaly detection — wrap with residual + Z-score |
| **NeuralProphet** | Active OSS successor; auto-regression + PyTorch backend; handles sub-daily data better than Prophet | Sub-daily forecasting + anomaly residuals | Drop-in API similar to Prophet |
| **Datadog Watchdog** | Built-in ML anomaly detection (no setup) | Ops + business metrics in Datadog | Vendor-managed; opaque model |
| **Snowflake Cortex — ANOMALY_DETECTION** | SQL function; runs in-warehouse | Anomaly checks alongside dbt models | Charges Snowflake credits |
| **BigQuery ML — `ML.DETECT_ANOMALIES`** | SQL function with ARIMA / k-means backends | Same-warehouse alerting on GA4 BigQuery export | |
| **AWS Lookout for Metrics** | **Shut down October 2025**; its API calls no longer work | Do not specify | Migrate to CloudWatch anomaly detection, Redshift ML, or Glue Data Quality ([AWS](https://aws.amazon.com/blogs/machine-learning/transitioning-off-amazon-lookout-for-metrics)) |
| **Statsig anomaly detection** | Embedded in Statsig; brand and customers run by Amplitude since May 2026 | A/B and product anomaly | Confirm roadmap with [Amplitude](https://www.amplitude.com/blog/amplitude-and-statsig-partnership) |
| **PostHog anomaly detection** | Built into insights dashboards | All-in-one Posthog stack | |

Pragmatic default for product/business metrics: run a simple in-warehouse Z-score (or `ML.DETECT_ANOMALIES` for seasonality-sensitive series) and route to Slack. Reach for Prophet/NeuralProphet only when seasonality decomposition is genuinely needed.

## Alert Types

| Alert Type | Description | Use Case | Channels |
|------------|-------------|----------|----------|
| **Threshold** | Static upper/lower bounds | Revenue, error rate | PagerDuty, Slack |
| **Anomaly** | Statistical deviation from baseline | DAU, conversion | Slack #metrics |
| **Trend** | Significant directional change | NPS, session duration | Slack #growth |
| **Missing Data** | Expected events not received | Tracking gaps | PagerDuty |
| **SLA** | Service level violations | Latency, uptime | PagerDuty |

## Z-Score Based Anomaly Detection

| Sensitivity | \|z\| threshold | Confidence |
|---|---|---|
| `low` | 3.0 | 99.7% |
| `medium` | 2.5 | 98.8% |
| `high` | 2.0 | 95.4% |

Configure metric, lookback days, sensitivity, and direction (`both`, `up`, `down`). Return "no anomaly" when the standard deviation is 0.

## Alert Rule Contract

Every rule declares `name`, `metric`, `condition` (`above`, `below`, `anomaly`, `missing`), `threshold`, `cooldownMinutes`, `channels`, and `severity` (`critical`, `warning`, `info`). Defaults:

| Rule | Condition | Cooldown | Channels | Severity |
|---|---|---|---|---|
| Revenue Drop | `daily_revenue` below 0.7 × baseline | 60 min | Slack + PagerDuty | critical |
| Conversion Anomaly | `signup_conversion_rate` anomaly | 120 min | Slack | warning |

Every alert message carries metric, current value, expected baseline, and change %.
