# MISTRAL_RESULTS — Mistral-7B-Instruct-v0.3 (seed 42, Kaggle, FP16 — DEVIATIONS D3)

v4 serving parameters (last 10 runs only, world2_ensemble_knowledge): gpu_memory_utilization 0.85,
parallel-workers 2 — serving parameters, not design pins. Bootstrap intervals: percentile bootstrap
over the 10 runs, B=10,000, seed 42. t-intervals use t(0.975, 9).

Per condition: 10 runs. Cumulative prediction error = sum over the 48 decision weeks of |predicted − actual weekly effect|. Mean restriction on the 0–100 scale.

## Per-condition outcomes

| Condition | Cum. cases mean | 95% t-interval | 95% bootstrap interval | Min–max | Cum. prediction error mean (t-interval) | Mean restriction (t-interval) |
|---|---:|---:|---:|---:|---:|---:|
| World 1 — Base | 187,464 | 143,079 – 231,850 | 155,095 – 228,059 | 104,643 – 336,672 | 13,449 (9,913 – 16,985) | 47.37 (45.74 – 48.99) |
| World 1 — Knowledge | 158,896 | 141,160 – 176,632 | 144,486 – 173,496 | 119,368 – 200,661 | 8,713 (7,715 – 9,711) | 48.35 (47.68 – 49.02) |
| World 1 — Ensemble | 321,067 | 295,151 – 346,983 | 299,401 – 341,521 | 258,161 – 369,895 | 19,189 (16,307 – 22,072) | 39.80 (37.59 – 42.02) |
| World 1 — Ensemble + Knowledge | 176,729 | 161,358 – 192,099 | 164,130 – 189,668 | 151,311 – 207,184 | 9,737 (8,628 – 10,846) | 48.35 (47.58 – 49.12) |
| World 2 — Base | 145,078 | 111,188 – 178,968 | 115,901 – 171,126 | 46,336 – 198,699 | 8,767 (5,059 – 12,474) | 34.25 (29.16 – 39.34) |
| World 2 — Knowledge | 122,722 | 85,669 – 159,775 | 91,760 – 152,849 | 43,318 – 206,463 | 5,736 (3,211 – 8,261) | 37.46 (32.07 – 42.85) |
| World 2 — Ensemble | 227,749 | 216,267 – 239,231 | 219,829 – 238,321 | 213,985 – 267,628 | 5,037 (4,688 – 5,385) | 21.25 (19.37 – 23.13) |
| World 2 — Ensemble + Knowledge | 144,775 | 127,443 – 162,107 | 130,806 – 159,273 | 110,441 – 185,319 | 3,067 (2,825 – 3,309) | 34.54 (31.96 – 37.11) |

## Effects vs Base (ratio of mean cumulative cases, bootstrap 95% interval)

| World | Setup | Ratio | 95% bootstrap interval | Change |
|---|---|---:|---:|---:|
| World 1 | Knowledge | 0.848 | 0.686 – 1.049 | -15.2% |
| World 1 | Ensemble | 1.713 | 1.390 – 2.104 | +71.3% |
| World 1 | Ensemble + Knowledge | 0.943 | 0.770 – 1.155 | -5.7% |
| World 2 | Knowledge | 0.846 | 0.609 – 1.165 | -15.4% |
| World 2 | Ensemble | 1.570 | 1.328 – 1.965 | +57.0% |
| World 2 | Ensemble + Knowledge | 0.998 | 0.821 – 1.268 | -0.2% |

## Reliability

- LLM calls logged (Kaggle): 23,791; parse events: 23,791; parse failures: 13 (0.05%). All 13 are
  ValueError from the authors' parser on non-JSON-compliant replies (prose instead of JSON, or a
  percentage written as '54%' / '40%'); the authors' code retries a failed parse up to 3 times, and
  all 80 runs completed, so every decision was eventually parsed.
- Missing-key parse events: 3 (0.01%) — one missing shutdown_percentage, one missing
  prediction_with_new_policy, one missing prediction_without_policy, each on a separate call whose
  parse still succeeded (the authors' parser defaults missing keys). Out-of-range shutdown values: 0.
  Negative predictions: 0. Unreadable-JSON parse events: 0. Reasoning stripped before parsing: 0 calls.
- Failed-run rate, Kaggle: 0 of 80 runs ultimately failed (0.0%); 80 of 80 completed across four
  kernel sessions. Session-level: v1 56 of 80 attempts failed, v2 16 of 56 remaining attempts failed,
  v3 10 of 16 remaining attempts failed, v4 0 of 10 failed. Every session failure was a vLLM CUDA OOM
  (EngineDeadError) killing the server, after which all later LLM calls failed with a connection error.

## Precision (cumulative cases)

| Condition | t-interval half-width | Runs needed for ±10% |
|---|---:|---:|
| World 1 — Base | ±23.7% of mean | 57 |
| World 1 — Knowledge | ±11.2% of mean | 13 |
| World 1 — Ensemble | ±8.1% of mean | 7 |
| World 1 — Ensemble + Knowledge | ±8.7% of mean | 8 |
| World 2 — Base | ±23.4% of mean | 55 |
| World 2 — Knowledge | ±30.2% of mean | 92 |
| World 2 — Ensemble | ±5.0% of mean | 3 |
| World 2 — Ensemble + Knowledge | ±12.0% of mean | 15 |
