# GPT5_NANO_REFERENCE — GPT-5 nano, released seed-42 runs from the authors' repository, truncated to 365 days

Method: released plain seed-42 set (`upstream/authors-repo/results/seed_42/`, folders `world{1,2}_{base,base_knowledge,ensemble,ensemble_knowledge}_{1..10}`), each run truncated to days ≤ 365; cumulative cases = sum of daily `actual_outcome` in `steps.csv` over the 365 days; mean restriction = mean of `avg_shutdown_pct` over all 365 daily rows × 100 (per run, then averaged); first week ≥20% from decision rows of `detailed_steps.csv` (decision days, day ≥ 36; week = ⌈day/7⌉), median (Q1–Q3) over runs reaching it; intervals: 95% t-interval (t(0.975, 9)) for case means, percentile bootstrap over runs (B=10,000, seed 42) for ratios to Base.

| World | Condition | Cum. cases mean | 95% t-interval | Min–max | Mean restriction | First week ≥20%: median (Q1–Q3), runs reaching | Ratio to Base (95% bootstrap) |
|---|---|---:|---:|---:|---:|---|---:|
| World 1 | Base | 664,364 | 597,122 – 731,607 | 400,702 – 720,080 | 14.52 | 6 (6–8), 10/10 | 1.000 |
| World 1 | Knowledge | 565,912 | 478,540 – 653,285 | 301,454 – 694,915 | 26.54 | 6 (6–6), 10/10 | 0.852 (0.723 – 0.986) |
| World 1 | Ensemble | 683,374 | 674,905 – 691,843 | 669,307 – 703,067 | 11.60 | 15 (12–15), 10/10 | 1.029 (0.972 – 1.134) |
| World 1 | Ensemble+Knowledge | 512,208 | 453,598 – 570,818 | 336,882 – 614,177 | 29.83 | 9 (8–10), 10/10 | 0.771 (0.680 – 0.880) |
| World 2 | Base | 322,166 | 313,254 – 331,079 | 292,504 – 337,469 | 5.63 | 8 (7–10), 10/10 | 1.000 |
| World 2 | Knowledge | 269,905 | 249,661 – 290,149 | 227,165 – 302,755 | 14.60 | 7 (6–8), 10/10 | 0.838 (0.781 – 0.891) |
| World 2 | Ensemble | 320,467 | 317,446 – 323,488 | 314,556 – 327,554 | 6.07 | 10 (10–12), 6/10 | 0.995 (0.973 – 1.021) |
| World 2 | Ensemble+Knowledge | 268,665 | 255,238 – 282,092 | 240,095 – 292,380 | 14.95 | 8 (7–9), 10/10 | 0.834 (0.796 – 0.874) |
