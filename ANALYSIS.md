# Analysis — decision regressions, checks and the median-runs section

Numbers and tables only. Methods: percentile bootstrap over the 10 runs, B=10,000, seed 42; 95% t-intervals use t(0.975, 9); ratios are ratios of condition means, bootstrap intervals from resampling runs within each condition independently. Cumulative cases per run = sum of daily `actual_outcome` over 365 days. Mean restriction per run = mean of `avg_shutdown_pct` over the 48 decision rows (days 36–365) × 100. Verification: recomputed per-condition mean cumulative cases match QWEN_RESULTS.md and MISTRAL_RESULTS.md for all 16 cells (script gate).

---

## Mistral-7B-Instruct-v0.3: ratios vs Base (recomputed)

| World | Setup | Ratio | 95% bootstrap interval |
|---|---|---:|---:|
| World 1 | Knowledge | 0.848 | 0.685 – 1.043 |
| World 1 | Ensemble | 1.713 | 1.400 – 2.097 |
| World 1 | Ensemble + Knowledge | 0.943 | 0.769 – 1.152 |
| World 2 | Knowledge | 0.846 | 0.604 – 1.168 |
| World 2 | Ensemble | 1.570 | 1.327 – 1.984 |
| World 2 | Ensemble + Knowledge | 0.998 | 0.823 – 1.278 |

## Mistral-7B-Instruct-v0.3: mean restriction per condition (recomputed)

| World | Condition | Mean restriction (0–100) | 95% t-interval |
|---|---|---:|---:|
| World 1 | Base | 47.37 | 45.74 – 48.99 |
| World 1 | Knowledge | 48.35 | 47.68 – 49.02 |
| World 1 | Ensemble | 39.80 | 37.59 – 42.02 |
| World 1 | Ensemble + Knowledge | 48.35 | 47.58 – 49.12 |
| World 2 | Base | 34.25 | 29.16 – 39.34 |
| World 2 | Knowledge | 37.46 | 32.07 – 42.85 |
| World 2 | Ensemble | 21.25 | 19.37 – 23.13 |
| World 2 | Ensemble + Knowledge | 34.54 | 31.96 – 37.11 |

## Ensemble spread of the 10 individual shutdown values

The per-decision standard deviation and range of the 10 individual shutdown values, and the exact share of decisions where all 10 values are identical, **cannot be computed** from the saved data. The authors' code returns the 10 individual Ensemble decisions to its caller but does not write them to any output file; `detailed_steps.csv` records only the aggregated (mean) values, and the adapter call log records model, seconds, token counts and parse flags only — no shutdown values and no run/condition/week identifier. Checked files: call log, `detailed_steps.csv`, `steps.csv`, `settings.json`, kernel batch log (QWEN_CHECKS.md and MISTRAL_CHECKS.md, method basis).

Bounded version, as reported in the checks files (check b). Basis: the models' raw shutdown outputs are integers (Qwen: 100.00% of 1,920 single-agent decisions; Mistral: 1,919 of 1,920, 99.95% — the single exception is World 1 Base run 5, day-50 decision, 62.5%). A decision whose mean of 10 is a non-integer percent cannot have had 10 identical members; a decision whose mean is exactly 0% had all 10 members at 0.

### Qwen3-8B — per-decision aggregated (mean) shutdown, % (from QWEN_CHECKS.md check b)

| Cell | Mean | Median | Q1 | Q3 | Min | Max | Mean = 0% (all 10 provably 0) | Non-integer mean (members provably differ) | Integer mean (upper bound on all-10-identical) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| World 1 — Ensemble | 3.46 | 2.00 | 1.00 | 4.00 | 0.00 | 18.10 | 5.4% | 62.9% | 37.1% |
| World 1 — Ensemble+Knowledge | 2.49 | 2.00 | 1.00 | 3.20 | 0.00 | 14.10 | 9.8% | 56.5% | 43.5% |
| World 2 — Ensemble | 2.34 | 2.00 | 1.80 | 2.90 | 0.00 | 7.00 | 0.4% | 59.0% | 41.0% |
| World 2 — Ensemble+Knowledge | 1.83 | 1.90 | 1.10 | 2.10 | 0.00 | 7.60 | 0.6% | 62.9% | 37.1% |
| Pooled — Ensemble | 2.90 | 2.00 | 1.60 | 3.10 | 0.00 | 18.10 | 2.9% | 60.9% | 39.1% |
| Pooled — Ensemble+Knowledge | 2.16 | 2.00 | 1.10 | 2.40 | 0.00 | 14.10 | 5.2% | 59.7% | 40.3% |

So, pooled: for Ensemble, the share of decisions where all 10 values were identical lies between 2.9% (provably identical, all zero) and 39.1% (integer means); at least 60.9% provably had differing members. For Ensemble+Knowledge the bounds are 5.2% to 40.3%; at least 59.7% provably had differing members. Consistency check: 99.9–100.0% of decision means have at most one decimal place in percent, as a mean of 10 integers must. Grouping individual call-log entries to decisions is not possible (the log carries no run/condition/week fields and four runs executed in parallel), so no per-decision statistic beyond the above can be recovered from the log.

### Mistral-7B-Instruct-v0.3 — per-decision aggregated (mean) shutdown, % (from MISTRAL_CHECKS.md check b)

| Cell | Mean | Median | Q1 | Q3 | Min | Max | Mean = 0% (all 10 provably 0) | Non-integer mean (members provably differ) | Integer mean (upper bound on all-10-identical) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| World 1 — Ensemble | 43.98 | 49.20 | 36.60 | 57.00 | 0.00 | 71.20 | 0.6% | 69.6% | 30.4% |
| World 1 — Ensemble+Knowledge | 53.60 | 58.50 | 47.30 | 61.60 | 12.00 | 69.10 | 0.0% | 83.3% | 16.7% |
| World 2 — Ensemble | 23.65 | 28.05 | 14.05 | 32.00 | 0.00 | 38.40 | 0.8% | 65.8% | 34.2% |
| World 2 — Ensemble+Knowledge | 38.30 | 39.90 | 35.77 | 45.00 | 7.00 | 48.00 | 0.0% | 81.7% | 18.3% |
| Pooled — Ensemble | 33.81 | 32.40 | 22.77 | 49.15 | 0.00 | 71.20 | 0.7% | 67.7% | 32.3% |
| Pooled — Ensemble+Knowledge | 45.95 | 45.70 | 38.40 | 58.50 | 7.00 | 69.10 | 0.0% | 82.5% | 17.5% |

So, pooled: for Ensemble, the share of decisions where all 10 values were identical lies between 0.7% (provably identical, all zero) and 32.3% (integer means); at least 67.7% provably had differing members. For Ensemble+Knowledge the bounds are 0.0% to 17.5%; at least 82.5% provably had differing members. Consistency check: 99.8% of decision means have at most one decimal place in percent, as a mean of 10 integers must; the 3 exceptions (9.95%, 9.55%, 47.08%) each prove a non-integer member in that decision. Grouping individual call-log entries to decisions is not possible (the log carries no run/condition/week fields and runs executed in parallel), so no per-decision statistic beyond the above can be recovered from the log.

## Single-agent decisions (Base, Knowledge) at exactly 0% (from the checks files, check c)

### Qwen3-8B (from QWEN_CHECKS.md check c)

| Cell | Decisions at 0% | Total decisions | Share |
|---|---:|---:|---:|
| World 1 — Base | 297 | 480 | 61.88% |
| World 1 — Knowledge | 256 | 480 | 53.33% |
| World 2 — Base | 177 | 480 | 36.88% |
| World 2 — Knowledge | 142 | 480 | 29.58% |
| **Pooled** | **872** | **1,920** | **45.42%** |

### Mistral-7B-Instruct-v0.3 (from MISTRAL_CHECKS.md check c)

| Cell | Decisions at 0% | Total decisions | Share |
|---|---:|---:|---:|
| World 1 — Base | 22 | 480 | 4.58% |
| World 1 — Knowledge | 5 | 480 | 1.04% |
| World 2 — Base | 44 | 480 | 9.17% |
| World 2 — Knowledge | 12 | 480 | 2.50% |
| **Pooled** | **83** | **1,920** | **4.32%** |

---

## Decision regressions (paper Appendix Table A2, Model 3 specification)

Method note. Specification mirrored from the authors' own regression code (`upstream/authors-repo/analysis/generate_all_plots.py`: `prepare_pooled_data` + `ols_regression`; `analysis/reproduce_regression_tables.py`, Table A2). OLS with conventional (non-robust) standard errors, SE = sqrt(MSE · diag((X′X)⁻¹)), MSE = SSR/(n−k). Dependent variable: `avg_shutdown_pct` on decision rows (0–1 fraction as recorded). Regressors (Model 3, the full model): last week's cases = previous decision row's daily `actual_outcome` within the run; last week's decision = previous decision row's `avg_shutdown_pct`; average cases / average decision in memory = means over the memories actually retrieved and shown to the agent that week, parsed from the logged `memory` text (cases as recorded; shutdown returned as a 0–1 fraction); Knowledge, Ensemble and Ensemble × Knowledge condition dummies. Pooled across the four conditions within each world; runs capped at the common maximum day (365 for all runs here, so no cap binds); rows dropped where any regressor or `llm_prediction_with_policy` is missing (the authors' dropna set), leaving decision days 36–365. Case coefficients are reported × 10⁻⁵, as in the paper's Table A2 display. GPT-5 nano rows use the released seed-42 plain runs in `upstream/authors-repo/results/seed_42/`, each run truncated to days ≤ 365 before pooling (the released runs carry the extended stopping rule and run past 365 days); all needed fields (`memory`, `actual_outcome`, `avg_shutdown_pct`, `llm_prediction_with_policy`) are present in those files.

### World 1 — coefficients (SE)

| Term | Qwen3-8B | Mistral-7B-Instruct-v0.3 | GPT-5 nano (released seed-42 runs) |
|---|---:|---:|---:|
| Last Week Cases | 0.528 (0.074) | 2.663 (0.393) | 3.058 (0.254) |
| Last Week Decision | 0.672 (0.018) | 0.643 (0.016) | 0.576 (0.019) |
| Avg Cases in Memory | -0.688 (0.109) | 1.421 (0.606) | -6.173 (0.338) |
| Avg Decision in Memory | 0.140 (0.026) | 0.127 (0.014) | 0.172 (0.026) |
| Knowledge | -0.001 (0.005) | 0.006 (0.004) | 0.012 (0.008) |
| Ensemble | -0.014 (0.005) | -0.041 (0.005) | -0.005 (0.007) |
| Ensemble × Knowledge | -0.000 (0.007) | 0.039 (0.006) | 0.012 (0.010) |
| Constant | 0.024 (0.004) | 0.120 (0.006) | 0.093 (0.007) |

Qwen3-8B: n = 1920, R² = 0.628, adj. R² = 0.627; Mistral-7B-Instruct-v0.3: n = 1920, R² = 0.823, adj. R² = 0.822; GPT-5 nano (released seed-42 runs): n = 1920, R² = 0.708, adj. R² = 0.706. Case-term coefficients × 10⁻⁵.

### World 2 — coefficients (SE)

| Term | Qwen3-8B | Mistral-7B-Instruct-v0.3 | GPT-5 nano (released seed-42 runs) |
|---|---:|---:|---:|
| Last Week Cases | 1.388 (0.405) | -0.527 (1.018) | 3.724 (0.802) |
| Last Week Decision | 0.448 (0.022) | 0.671 (0.018) | 0.575 (0.019) |
| Avg Cases in Memory | -2.521 (0.394) | -0.032 (1.148) | -12.141 (0.806) |
| Avg Decision in Memory | 0.247 (0.034) | 0.128 (0.018) | -0.016 (0.025) |
| Knowledge | 0.000 (0.003) | 0.007 (0.004) | 0.030 (0.005) |
| Ensemble | -0.020 (0.003) | -0.030 (0.005) | 0.001 (0.004) |
| Ensemble × Knowledge | -0.002 (0.004) | 0.025 (0.006) | -0.001 (0.006) |
| Constant | 0.036 (0.004) | 0.093 (0.006) | 0.086 (0.006) |

Qwen3-8B: n = 1920, R² = 0.491, adj. R² = 0.489; Mistral-7B-Instruct-v0.3: n = 1920, R² = 0.778, adj. R² = 0.777; GPT-5 nano (released seed-42 runs): n = 1920, R² = 0.699, adj. R² = 0.698. Case-term coefficients × 10⁻⁵.

## Offline mean-versus-median gap

Cannot be computed from the saved data. The 10 individual shutdown values per Ensemble decision were not persisted for either model (same basis as the Ensemble-spread section above: the authors' code aggregates in memory and writes only the mean; the call log carries no values). No per-decision median of the 10 values exists in any saved file, so the distribution of (median − mean) has no inputs. No numbers are reported for this analysis.

## Repeatability against outcome: coefficient of variation of cumulative cases

CV = SD across the 10 runs / mean across the 10 runs (SD with ddof = 1).

| Model | World | Condition | Mean cum. cases | CV |
|---|---|---|---:|---:|
| Qwen3-8B | World 1 | Base | 695,007 | 0.120 |
| Qwen3-8B | World 1 | Knowledge | 700,944 | 0.067 |
| Qwen3-8B | World 1 | Ensemble | 774,077 | 0.029 |
| Qwen3-8B | World 1 | Ensemble + Knowledge | 785,303 | 0.012 |
| Qwen3-8B | World 2 | Base | 308,187 | 0.070 |
| Qwen3-8B | World 2 | Knowledge | 305,294 | 0.048 |
| Qwen3-8B | World 2 | Ensemble | 338,981 | 0.008 |
| Qwen3-8B | World 2 | Ensemble + Knowledge | 341,590 | 0.006 |
| Mistral-7B-Instruct-v0.3 | World 1 | Base | 187,464 | 0.331 |
| Mistral-7B-Instruct-v0.3 | World 1 | Knowledge | 158,896 | 0.156 |
| Mistral-7B-Instruct-v0.3 | World 1 | Ensemble | 321,067 | 0.113 |
| Mistral-7B-Instruct-v0.3 | World 1 | Ensemble + Knowledge | 176,729 | 0.122 |
| Mistral-7B-Instruct-v0.3 | World 2 | Base | 145,078 | 0.327 |
| Mistral-7B-Instruct-v0.3 | World 2 | Knowledge | 122,722 | 0.422 |
| Mistral-7B-Instruct-v0.3 | World 2 | Ensemble | 227,749 | 0.070 |
| Mistral-7B-Instruct-v0.3 | World 2 | Ensemble + Knowledge | 144,775 | 0.167 |

## Reaction timing

Method note. Per run, on the 48 decision rows (days 36–365): restriction = `avg_shutdown_pct` × 100; cases = `actual_with_policy_week`. Calendar week = ⌈day/7⌉ (day 36 → week 6). First-week measures: first decision week the restriction reaches the threshold; the median and IQR are over the runs that reach it, and the share of the 10 runs reaching it is reported alongside. Peak restriction week = week of the maximum restriction; peak cases week = week of the maximum `actual_with_policy_week`; lag = peak restriction week − peak cases week. Reversals: count of decision steps t where sign(Δ_t) ≠ sign(Δ_{t−1}), both Δ nonzero, and |Δ_t| ≥ 10 points, Δ = week-to-week change in restriction. Summaries are the median (Q1–Q3) across the 10 runs.

| Model | World | Condition | First ≥20%: median (Q1–Q3), runs reaching | First ≥50%: median (Q1–Q3), runs reaching | Peak restriction wk | Peak cases wk | Lag (wk) | Reversals |
|---|---|---|---|---|---|---|---|---|
| Qwen3-8B | World 1 | Base | 10 (8–11), 10/10 | 13 (10–18), 4/10 | 16 (12–19) | 22 (22–24) | -8 (-11–-3) | 4 (3–5) |
| Qwen3-8B | World 1 | Knowledge | 11 (9–12), 10/10 | 17 (14–18), 5/10 | 17 (12–20) | 22 (22–22) | -6 (-10–-2) | 3 (2–4) |
| Qwen3-8B | World 1 | Ensemble | — , 0/10 | — , 0/10 | 20 (17–25) | 19 (19–22) | -2 (-3–4) | 0 (0–0) |
| Qwen3-8B | World 1 | Ensemble + Knowledge | — , 0/10 | — , 0/10 | 16 (15–22) | 19 (19–22) | -3 (-6–2) | 0 (0–0) |
| Qwen3-8B | World 2 | Base | 12 (11–14), 9/10 | — , 0/10 | 13 (11–15) | 22 (22–25) | -10 (-11–-8) | 4 (2–6) |
| Qwen3-8B | World 2 | Knowledge | 9 (8–10), 9/10 | 17 (17–17), 1/10 | 10 (9–14) | 22 (22–26) | -12 (-18–-11) | 4 (2–6) |
| Qwen3-8B | World 2 | Ensemble | — , 0/10 | — , 0/10 | 16 (16–19) | 22 (22–22) | -6 (-6–-3) | 0 (0–0) |
| Qwen3-8B | World 2 | Ensemble + Knowledge | — , 0/10 | — , 0/10 | 18 (10–34) | 22 (22–22) | -4 (-12–12) | 0 (0–0) |
| Mistral-7B-Instruct-v0.3 | World 1 | Base | 8 (7–8), 10/10 | 12 (8–14), 10/10 | 25 (22–28) | 22 (20–29) | 5 (-2–6) | 2 (0–3) |
| Mistral-7B-Instruct-v0.3 | World 1 | Knowledge | 6 (6–7), 10/10 | 10 (8–13), 10/10 | 28 (26–29) | 26 (22–26) | 4 (3–6) | 2 (1–3) |
| Mistral-7B-Instruct-v0.3 | World 1 | Ensemble | 14 (13–14), 10/10 | 18 (18–19), 10/10 | 25 (24–28) | 16 (16–16) | 8 (7–12) | 2 (0–3) |
| Mistral-7B-Instruct-v0.3 | World 1 | Ensemble + Knowledge | 7 (6–7), 10/10 | 21 (19–22), 10/10 | 32 (30–36) | 26 (26–26) | 6 (4–12) | 0 (0–0) |
| Mistral-7B-Instruct-v0.3 | World 2 | Base | 8 (7–9), 10/10 | 10 (9–10), 6/10 | 10 (10–33) | 22 (18–28) | -5 (-15–14) | 1 (0–2) |
| Mistral-7B-Instruct-v0.3 | World 2 | Knowledge | 6 (6–8), 10/10 | 10 (8–14), 8/10 | 18 (10–28) | 26 (22–41) | -14 (-26–6) | 2 (1–3) |
| Mistral-7B-Instruct-v0.3 | World 2 | Ensemble | 22 (20–22), 10/10 | — , 0/10 | 32 (26–33) | 22 (17–22) | 10 (9–16) | 0 (0–0) |
| Mistral-7B-Instruct-v0.3 | World 2 | Ensemble + Knowledge | 8 (7–9), 10/10 | — , 0/10 | 46 (37–49) | 24 (22–26) | 22 (15–24) | 0 (0–0) |

## Forecasts

Method note. Per decision row (48 per run, days 36–365), pooled across the 10 runs of each cell (480 decisions per cell): bias = mean of (`llm_prediction_without_policy` − `actual_without_policy_week`); MAE = mean of |`llm_prediction_without_policy` − `actual_without_policy_week`|. Realised cases field: `actual_without_policy_week` on decision rows. Share: among decision rows with restriction > 0, the share where `llm_prediction_with_policy` < `llm_prediction_without_policy`.

| Model | World | Condition | Bias | MAE | Decisions with restriction > 0 | Share pred. with policy < pred. without |
|---|---|---|---:|---:|---:|---:|
| Qwen3-8B | World 1 | Base | -52.1 | 711.5 | 183 | 0.973 (178/183) |
| Qwen3-8B | World 1 | Knowledge | 271.3 | 819.9 | 224 | 0.942 (211/224) |
| Qwen3-8B | World 1 | Ensemble | 196.2 | 896.1 | 454 | 0.958 (435/454) |
| Qwen3-8B | World 1 | Ensemble + Knowledge | 548.4 | 1,064.2 | 433 | 0.917 (397/433) |
| Qwen3-8B | World 2 | Base | -47.3 | 136.1 | 303 | 0.954 (289/303) |
| Qwen3-8B | World 2 | Knowledge | 14.7 | 139.0 | 338 | 0.967 (327/338) |
| Qwen3-8B | World 2 | Ensemble | -19.1 | 127.8 | 478 | 0.998 (477/478) |
| Qwen3-8B | World 2 | Ensemble + Knowledge | 63.3 | 131.7 | 477 | 1.000 (477/477) |
| Mistral-7B-Instruct-v0.3 | World 1 | Base | -6.4 | 340.8 | 458 | 0.954 (437/458) |
| Mistral-7B-Instruct-v0.3 | World 1 | Knowledge | -16.3 | 208.2 | 475 | 0.992 (471/475) |
| Mistral-7B-Instruct-v0.3 | World 1 | Ensemble | 57.5 | 543.8 | 477 | 0.948 (452/477) |
| Mistral-7B-Instruct-v0.3 | World 1 | Ensemble + Knowledge | -2.8 | 245.9 | 480 | 1.000 (480/480) |
| Mistral-7B-Instruct-v0.3 | World 2 | Base | 140.8 | 225.5 | 436 | 0.970 (423/436) |
| Mistral-7B-Instruct-v0.3 | World 2 | Knowledge | 52.9 | 147.6 | 468 | 0.979 (458/468) |
| Mistral-7B-Instruct-v0.3 | World 2 | Ensemble | 38.0 | 154.4 | 476 | 0.989 (471/476) |
| Mistral-7B-Instruct-v0.3 | World 2 | Ensemble + Knowledge | -18.0 | 85.9 | 480 | 1.000 (480/480) |

---

## Median runs (Mistral-7B-Instruct-v0.3, Ensemble with median aggregation)

| World | Setup | Cum. cases mean | 95% t-interval | Min–max | Ratio to Base (95% bootstrap) | Median-to-mean ratio (95% bootstrap) | Mean restriction | CV |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| World 1 | Base | 187,464 | 143,079 – 231,850 | 104,643 – 336,672 | 1.000 | — | 47.37 | 0.331 |
| World 1 | Ensemble (mean) | 321,067 | 295,151 – 346,983 | 258,161 – 369,895 | 1.713 (1.399 – 2.098) | — | 39.80 | 0.113 |
| World 1 | Ensemble (median) | 228,077 | 182,561 – 273,592 | 155,948 – 338,101 | 1.217 (0.945 – 1.556) | 0.710 (0.596 – 0.846) | 47.88 | 0.279 |
| World 2 | Base | 145,078 | 111,188 – 178,968 | 46,336 – 198,699 | 1.000 | — | 34.25 | 0.327 |
| World 2 | Ensemble (mean) | 227,749 | 216,267 – 239,231 | 213,985 – 267,628 | 1.570 (1.323 – 1.981) | — | 21.25 | 0.070 |
| World 2 | Ensemble (median) | 195,353 | 180,067 – 210,639 | 145,876 – 217,855 | 1.347 (1.129 – 1.698) | 0.858 (0.788 – 0.919) | 26.50 | 0.109 |

Reaction timing, Ensemble (median) — same definitions as the reaction-timing section:

| World | First ≥20%: median (Q1–Q3), runs reaching | First ≥50%: median (Q1–Q3), runs reaching | Peak restriction wk | Peak cases wk | Lag (wk) | Reversals |
|---|---|---|---|---|---|---|
| World 1 | 10 (7–12), 10/10 | 18 (15–19), 10/10 | 25 (24–26) | 16 (16–18) | 8 (5–10) | 2 (2–2) |
| World 2 | 9 (8–10), 10/10 | 49 (49–49), 1/10 | 25 (23–26) | 22 (22–25) | 3 (1–4) | 0 (0–0) |

Offline-gap note, repeated for this section: the offline first-step gap (median − mean of the 10 shutdown values per decision) cannot be placed beside these rows. The per-decision individual values were not saved for the mean-aggregation runs, so no offline gap exists to compare against the full median-aggregation runs above.

Ensemble + Knowledge, mean vs median aggregation (added 2026-12-06, when the median EK runs landed; the median tree is now complete at 40/40 — 20 Ensemble and 20 Ensemble + Knowledge runs):

| World | Setup | Cum. cases mean | 95% t-interval | Min–max | Ratio to Base (95% bootstrap) | Median-to-mean ratio (95% bootstrap) | Mean restriction | CV |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| World 1 | Ensemble + Knowledge (mean) | 176,729 | 161,358 – 192,099 | 151,311 – 207,184 | 0.943 (0.769 – 1.158) | — | 48.35 | 0.122 |
| World 1 | Ensemble + Knowledge (median) | 160,570 | 153,820 – 167,321 | 148,143 – 175,294 | 0.857 (0.706 – 1.038) | 0.909 (0.839 – 0.986) | 48.61 | 0.059 |
| World 2 | Ensemble + Knowledge (mean) | 144,775 | 127,443 – 162,107 | 110,441 – 185,319 | 0.998 (0.822 – 1.278) | — | 34.54 | 0.167 |
| World 2 | Ensemble + Knowledge (median) | 157,474 | 140,516 – 174,433 | 125,147 – 193,802 | 1.085 (0.897 – 1.391) | 1.088 (0.951 – 1.238) | 32.51 | 0.151 |

Reaction timing, Ensemble + Knowledge (median) — same definitions as the reaction-timing section:

| World | First ≥20%: median (Q1–Q3), runs reaching | First ≥50%: median (Q1–Q3), runs reaching | Peak restriction wk | Peak cases wk | Lag (wk) | Reversals |
|---|---|---|---|---|---|---|
| World 1 | 6 (6–6), 10/10 | 16 (11–20), 10/10 | 29 (27–30) | 26 (26–26) | 2 (1–4) | 0 (0–0) |
| World 2 | 6 (6–7), 10/10 | — , 0/10 | 36 (27–46) | 22 (22–26) | 10 (4–21) | 0 (0–0) |


