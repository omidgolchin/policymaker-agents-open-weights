# QWEN_RESULTS — Qwen/Qwen3-8B (seed 42, Kaggle, FP16 — DEVIATIONS D2)

Per condition: 10 runs. Cumulative prediction error = sum over the 48 decision weeks of |predicted − actual weekly effect|. Mean restriction on the 0–100 scale.

## Per-condition outcomes

| Condition | Cum. cases mean | 95% t-interval | 95% bootstrap interval | Min–max | Cum. prediction error mean (t-interval) | Mean restriction (t-interval) |
|---|---:|---:|---:|---:|---:|---:|
| World 1 — Base | 695,007 | 635,360 – 754,655 | 643,928 – 740,672 | 522,800 – 794,380 | 13,246 (2,599 – 23,893) | 10.54 (5.35 – 15.73) |
| World 1 — Knowledge | 700,944 | 667,583 – 734,304 | 672,728 – 727,076 | 624,158 – 755,468 | 15,216 (12,037 – 18,396) | 9.84 (6.73 – 12.95) |
| World 1 — Ensemble | 774,077 | 757,747 – 790,407 | 759,691 – 786,034 | 723,646 – 791,233 | 15,864 (14,037 – 17,691) | 3.17 (1.64 – 4.70) |
| World 1 — Ensemble + Knowledge | 785,303 | 778,493 – 792,113 | 778,942 – 789,602 | 760,063 – 792,712 | 20,228 (18,530 – 21,926) | 2.28 (1.40 – 3.16) |
| World 2 — Base | 308,187 | 292,710 – 323,664 | 293,799 – 319,019 | 254,300 – 330,258 | 2,599 (2,121 – 3,077) | 7.69 (5.01 – 10.37) |
| World 2 — Knowledge | 305,294 | 294,732 – 315,857 | 296,489 – 314,091 | 274,697 – 334,300 | 3,030 (2,647 – 3,413) | 8.32 (6.42 – 10.21) |
| World 2 — Ensemble | 338,981 | 337,026 – 340,937 | 337,421 – 340,614 | 334,742 – 344,267 | 4,172 (4,111 – 4,234) | 2.12 (1.76 – 2.49) |
| World 2 — Ensemble + Knowledge | 341,590 | 340,040 – 343,140 | 340,301 – 342,830 | 338,066 – 344,554 | 4,082 (3,983 – 4,182) | 1.66 (1.35 – 1.97) |

## Effects vs Base (ratio of mean cumulative cases, bootstrap 95% interval)

| World | Setup | Ratio | 95% bootstrap interval | Change |
|---|---|---:|---:|---:|
| World 1 | Knowledge | 1.009 | 0.936 – 1.098 | +0.9% |
| World 1 | Ensemble | 1.114 | 1.042 – 1.205 | +11.4% |
| World 1 | Ensemble + Knowledge | 1.130 | 1.060 – 1.223 | +13.0% |
| World 2 | Knowledge | 0.991 | 0.945 – 1.045 | -0.9% |
| World 2 | Ensemble | 1.100 | 1.062 – 1.152 | +10.0% |
| World 2 | Ensemble + Knowledge | 1.108 | 1.070 – 1.162 | +10.8% |

## Reliability

- LLM calls logged (Kaggle): 22,347; parse events: 22,347; parse failures: 0 (0.00%).
- Out-of-range / missing-key / negative-prediction / unreadable-JSON parse events: 0 (0.00%). Reasoning stripped before parsing: 0 calls.
- Failed-run rate, Kaggle: 0 of 80 runs failed (0.0%); 80 of 80 completed across two kernel sessions.
- Failed-run rate, Modal (earlier attempt, runs discarded per DEVIATIONS D2): 50 of 70 attempted runs failed (71.4%); 20 of 80 completed; 10 runs never attempted before the route was abandoned. 70 run-error events across the five Modal batch logs.

## Precision (cumulative cases)

| Condition | t-interval half-width | Runs needed for ±10% |
|---|---:|---:|
| World 1 — Base | ±8.6% of mean | 8 |
| World 1 — Knowledge | ±4.8% of mean | 3 |
| World 1 — Ensemble | ±2.1% of mean | 1 |
| World 1 — Ensemble + Knowledge | ±0.9% of mean | 1 |
| World 2 — Base | ±5.0% of mean | 3 |
| World 2 — Knowledge | ±3.5% of mean | 2 |
| World 2 — Ensemble | ±0.6% of mean | 1 |
| World 2 — Ensemble + Knowledge | ±0.5% of mean | 1 |
