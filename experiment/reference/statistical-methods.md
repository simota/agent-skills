# Statistical Methods for Experiments

Purpose: Method selection and the evidence behind the Experiment Core Contract. Test formulas, posterior math, and reference implementations are model-known; use a tested library (SciPy, statsmodels, PyMC) instead of hand-written CDF or sampler code.

## Test Selection Guide

| Metric Type | Test | When to Use |
|-------------|------|-------------|
| Binary (conversion) | Z-test for proportions | Standard A/B test |
| Continuous (revenue) | Welch's t-test | Revenue per user |
| Count (clicks) | Chi-square | Multiple categories |
| Time-to-event | Log-rank test | Time to conversion |

Do not rely on p-value alone. Always report effect size (absolute and relative lift), confidence interval, and practical significance. Peeking needs always-valid inference (`sequential-testing.md`; Johari et al. 2022, *Operations Research*, https://pubsonline.informs.org/doi/10.1287/opre.2021.2135). Bayesian reporting -> `bayesian-ab.md`.

## Sample Size And Duration

- State whether the MDE is relative or absolute. Mixing them up changes the sample size by orders of magnitude.
- Defaults: 80% power, 5% significance, two-sided. Compute with a library, then sanity-check against this table (per variant, relative lift):

| Baseline | 5% lift | 10% lift | 20% lift |
|----------|---------|----------|----------|
| 1% | 637K | 163K | 43K |
| 3% | 208K | 53K | 14K |
| 5% | 122K | 31K | 8.2K |
| 10% | 58K | 15K | 3.8K |
| 20% | 26K | 6.5K | 1.7K |

- Duration = sample per variant × variants ÷ *eligible* daily users, rounded up to full weeks.
- Minimum 7 days (weekly pattern). Above 30 days novelty effects and cookie churn distort the result; raise the MDE or reduce variance instead.

## CUPED

**Variance reduction** is `Cor(Y, X)²`: 25% at correlation 0.5, 64% at 0.8.

**When to apply CUPED:**
- Pre-experiment data for the same metric is available
- The covariate correlates with the outcome metric (|Cor| > 0.2)
- You need to reduce experiment duration without sacrificing power

Compute θ on the pooled data of all variants, never per variant.

### CUPED Variants

Pick by data availability and platform support.

| Variant | Mechanism | Key paper / origin | Use when |
|---------|-----------|--------------------|----------|
| Classical CUPED | Single pre-experiment covariate (typically prior-period outcome) | Deng et al. (Microsoft, WSDM 2013) | Strong pre-period signal, simple metric |
| **CUPAC** | ML model (e.g., GBM) predicts Y from pre-experiment features; prediction used as covariate | DoorDash — Jeff Li, Yixin Tang, Jared Bauman (2020 DoorDash Engineering blog) | Multiple pre-period features, non-linear relations |
| **MLRATE** | Cross-fit ML regression-adjusted treatment effect; consistent + asymptotically normal even with weak ML | Guo, Coey, Konutgan, Li, Schoener, Goldman (NeurIPS 2021) — at Meta/Facebook, ~70% variance reduction vs diff-in-means across 48 metrics, ~19% over univariate CUPED | Heterogeneous metrics, big-ML environment |
| **CUPED++** | Adds *assignment-time* covariates (device, region, traffic source) as additional regression terms; works even with no pre-experiment data (e.g., onboarding flows) | Eppo (now "Eppo by Datadog" after May 2025 acquisition); per Eppo: up to ~65% faster experiments | New-user experiments, when pre-period data is missing |
| **Full regression adjustment (Negi-Wooldridge)** | Treats CUPED as a special case of regression adjustment with heterogeneous treatment effects; tighter CIs than classical CUPED | Negi & Wooldridge (2021, *Econometric Reviews*); Spotify Confidence uses this as the default estimator | Heterogeneous treatment effects across covariates |
| **Pre + in-experiment combined** | Combines pre-experiment covariates with early-period (in-experiment) covariates while avoiding post-treatment bias | Guo et al., "Variance reduction combining pre-experiment and in-experiment data" (arXiv:2410.09027, 2024 / PMLR 2026) | When in-experiment early outcomes add precision over pre-period only |

Anti-pattern: using a treatment-influenced covariate (anything measured after exposure) as a CUPED control variate introduces bias — covariates must be either strictly pre-experiment, or carefully orthogonalized as in the Guo et al. (2024) framework.

## Thompson Sampling

Use a bandit instead of an A/B test only when the reward is immediate, minimizing regret during the run matters more than an unbiased effect estimate, and variants have no complex interactions. Effect estimates from adaptively allocated traffic are biased; do not report them as A/B results.

---

## Core Contract — Long Form with Sources (SKILL.md excerpt)

- Define a falsifiable hypothesis using the PICOT framework (Population, Intervention, Control, Outcome, Time) before designing any experiment.
- Calculate required sample size with power analysis (80%+ power, 5% significance). Benchmark: 10% relative lift on a 3% baseline requires ~53,000 users per group (two-sided).
- Run experiments for a minimum of 7–14 days (capture full weekly cycles); if required duration exceeds 4–6 weeks, the MDE is likely too small to be practically significant.
- Use control groups and pre-register primary metrics before launch.
- Document all parameters (baseline, MDE, duration, variants) before launch.
- Apply sequential testing when early stopping is needed. Prefer anytime-valid methods — confidence sequences (mSPRT, asymptotic CS) — for continuous monitoring, as they allow continuous monitoring without pre-specifying the number of interim analyses; use group sequential α-spending when interim looks are pre-specified. Sequential tests excel at detecting losers early but are not designed for declaring winners ahead of schedule.
- Run SRM check (chi-squared, p < 0.001) before analyzing results; halt and investigate if SRM detected.
- Recommend CUPED/CUPAC variance reduction when pre-experiment covariate data is available — achieves ~50% variance reduction (Bing benchmark), effectively halving required sample size. Use a 7-day pre-exposure window. Not effective for new users without historical data. For heavy-tailed metrics (revenue, session duration), apply Winsorization (cap at percentile threshold, e.g., 99th) as the fastest standalone variance reduction method, or combine CUPED with Winsorization/trimmed means for greater sensitivity gains; do not Winsorize revenue metrics when whale users (<2% of users) drive majority of revenue — capping underplays their impact and biases treatment effect estimates. When in-experiment covariate data is available (e.g., early-period outcomes), combining pre-experiment and in-experiment covariates can yield additional variance reduction beyond CUPED/CUPAC alone without introducing bias (Source: arxiv.org/abs/2410.09027). Modern platforms offer evolved variants: CUPED++ (Eppo by Datadog) and full regression adjustment (Negi & Wooldridge 2021, Spotify Confidence) provide improved precision over classical CUPED. MLRATE (Machine Learning Regression-Adjusted Treatment Effect Estimator; Guo et al. 2021, Facebook/Princeton) extends CUPAC using gradient boosting to maximize variance reduction via ML-predicted covariates.
- Use switchback designs when network effects or interference make user-level randomization invalid (marketplaces, pricing, logistics). For sustained interference (not time-varying), prefer cluster randomization — group users by geography, entity, or behavior cluster and randomize at the cluster level. Use delta-method variance estimation for cluster-aggregated ratio metrics. Airbnb's pricing meta-experiment showed 20%+ of individual-level treatment effect estimates were attributable to interference bias eliminated by clustering.
- Prefer per-user metrics over per-session metrics when randomization unit is the user. Session-based metrics violate the independence assumption (sessions within the same user are correlated) and create denominator bias — if the treatment changes session frequency, averaging by sessions biases results toward the worse variation. Use per-user or per-eligible-user denominators as default.
- When a single primary metric is insufficient, define an Overall Evaluation Criterion (OEC) — a composite metric with explicit component weights that aligns short-term experiment outcomes with long-term business goals. Pre-register the OEC formula and weights before experiment launch.
- Apply multiple comparison correction when testing multiple variants or metrics: use Benjamini-Hochberg FDR for exploratory analysis with many metrics (controls false discovery proportion); use Bonferroni/Holm-Bonferroni for confirmatory tests with few primary metrics (controls family-wise error rate).
- Deliver experiment reports with confidence intervals, effect sizes, and actionable recommendations.
- Filter bot and invalid traffic before analysis; unfiltered bot traffic (5–30% of web traffic) creates phantom wins and distorts metric calculations.
- Use server-side or 1st-party cookie assignment for experiment user identification; ~50% of web traffic (Safari/Firefox) blocks 3rd-party cookies, causing assignment drift and inflated unique-user counts in client-side-only implementations.
- Flag guardrail violations immediately.
- Apply `_common/OPUS_5_AUTHORING.md` for portable authoring; resolve runtime facts only through `_common/CLI_COMPATIBILITY.md`.
