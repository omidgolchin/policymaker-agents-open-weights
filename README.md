# AI policymakers on open-weight models: what changes when the model and the averaging rule change

This repository reruns the experiment of Aoki & Ghaffarzadegan, *AI Agents as Policymakers in Simulated Epidemics* (2026, [arXiv:2601.04245](https://arxiv.org/abs/2601.04245)), using the authors' own public code and their prompts unchanged, with two open-weight models in place of the original model: Qwen3-8B and Mistral-7B-Instruct-v0.3. In the experiment, an LLM mayor sets a weekly restriction level (0–100) in a simulated SEIR epidemic, predicts cases, and explains its decision; in the Ensemble setups, ten answers per decision are combined into one. Each setup was run 10 times per world, and every effect below is reported with a run-to-run interval.

The headline: **the effects depend on the model and on how the answers are combined.**

![Main chart](figures/main_chart.svg)

*Cumulative cases indexed to each model's own Base (= 1.0), mean of 10 runs, bootstrap 95% intervals. Median setups in the main design were run for Mistral only. GPT-5 nano markers are computed from the runs released in the authors' repository — released runs, cut to 365 days, model field not recorded, extended stopping rule truncated, files dated mid-2026 — not from our pipeline.*

## Findings

### 1. Policy inertia holds across models

In the decision regression (the paper's Table A2 specification, pooled within world), last week's decision is the largest coefficient for every model: World 1 — Qwen 0.67, Mistral 0.64, released GPT-5 nano 0.58; World 2 — 0.45, 0.67, 0.58 (standard errors 0.02 or less). The paper's own regression finding holds when the model changes. One coefficient does differ: average cases in memory is negative for GPT-5 nano and Qwen, and not negative for Mistral (World 1: +1.42, SE 0.61; World 2: −0.03, SE 1.15).

### 2. Mean vs median: how the ten answers are combined changes the outcome

With the **mean**, the Ensemble did worse than Base in both open models, through lower and later restriction:

- Cases vs Base — Qwen ×1.11 (World 1, 95% CI 1.04–1.21) and ×1.10 (World 2, 1.06–1.15); Mistral ×1.71 (1.40–2.10) and ×1.57 (1.33–1.98). Released GPT-5 nano: ×1.03 (0.97–1.13) and ×1.00.
- Mean restriction falls — Qwen 10.5% → 3.2% (World 1); Mistral 47.4% → 39.8% (World 1) and 34.3% → 21.3% (World 2).
- Action comes later — Mistral first reaches 20% restriction in week 14 vs week 8 for Base (World 1), and week 22 vs week 8 (World 2). Qwen's Ensemble never reaches 20% at all, while its Base reaches it in 10 of 10 runs.
- In the regression, the Ensemble term is negative for both open models with last week's decision held fixed (Qwen −0.014/−0.020; Mistral −0.041/−0.030), and about zero for released GPT-5 nano.

*Inference:* averaging pulls the decision down whenever some members answer near zero, and because last week's decision anchors this week's, the lower value carries forward. This matches the paper's own explanation — one agent's extreme decision pulls the average — and its phrase "amplifying policy inertia".

With the **median**, for Mistral, in this setup, much of that loss is recovered:

- Ensemble cases, median ÷ mean: ×0.71 (World 1, 95% CI 0.60–0.85) and ×0.86 (World 2, 0.79–0.92). Against Base, the median Ensemble stands at ×1.22 (World 1, 0.95–1.56 — the interval includes 1) and ×1.35 (World 2, 1.13–1.70).
- Restriction rises back toward Base (47.9% vs 39.8% in World 1; 26.5% vs 21.3% in World 2), and the first week at 20% restriction moves back to weeks 10 and 9, close to Base's week 8.
- Ensemble+Knowledge is mixed: median ÷ mean ×0.91 in World 1 (0.84–0.99) and ×1.09 in World 2 (0.95–1.24 — the interval includes 1).

*Inference:* the median matters when some members answer at the low extreme, which happens without the knowledge text. With the knowledge text, Mistral's decisions never reach 0% (minimum 7–12%), so the mean and the median differ less.

A later pilot-scale test of the median on a third model (Qwen2.5-7B) is reported below; it was inconclusive.

### 3. Knowledge: timing and forecasts moved for Mistral; the case effect is unresolved at 10 runs

For Mistral, adding the knowledge text moved behaviour without resolving the case count: the first week at 20% restriction is week 6 vs week 8 in both worlds, and forecast error falls (MAE 341 → 208 in World 1, −39%; 226 → 148 in World 2, −35%). Cases stand at ×0.85 in both worlds, but the intervals (0.69–1.04; 0.60–1.17) include 1 — **about 15% fewer cases, not distinguishable from no change at 10 runs**.

For Qwen, cases are unchanged (intervals 0.94–1.10 and 0.95–1.05). Its forecasts become higher (bias −52 → +271 in World 1) but its restriction does not rise (10.5% vs 9.8%). *Inference:* the text changed what Qwen predicts more than what it does.

In the released GPT-5 nano runs, Knowledge stands at ×0.85 in World 1 (0.72–0.99) — about 15% fewer cases — and ×0.84 in World 2 (0.78–0.89), about 16% fewer cases.

### 4. How many runs are enough depends on the model

Run-to-run variability under Base differs sharply by model: coefficient of variation of cumulative cases, Qwen 0.12 / 0.07 (Worlds 1 / 2), Mistral 0.33 / 0.33. At 10 runs per condition, the smallest effect resolvable at 80% power is roughly 12% for Qwen (World 1), roughly 30% for Mistral (World 1), and roughly 45–50% for Mistral (World 2) — all by a log-ratio t approximation. For ±10% precision on each condition's own mean, Mistral would need about 55–92 runs per condition (Base 55–57 across the two worlds; Knowledge in World 2, 92). Ten runs are enough for some models and not for others. Ensembles cut run-to-run spread by 3–10× (Mistral World 1 CV 0.33 → 0.11; Qwen 0.12 → 0.03) — but with the mean, that stability came with worse outcomes.

### 5. Scale differs by model

Under Base in World 1, Qwen (10.5% mean restriction, 695k cases) and released GPT-5 nano (14.5%, 664k) sit close together, while Mistral restricts about 47% and ends with about 187k cases — the model's own stance moves outcomes more than any intervention tested here.

## Results

Cumulative cases (mean of 10 runs), ratio to the model's own Base with bootstrap 95% interval, and mean restriction. Restriction is shown next to cases throughout: fewer cases with heavier restriction is not automatically better policy, and no restriction cost is scored anywhere in this experiment.

**World 1**

| Model | Setup | Cum. cases | Ratio to Base (95% CI) | Mean restriction |
|---|---|---:|---:|---:|
| Qwen3-8B | Base | 695,007 | 1.000 | 10.5% |
| Qwen3-8B | Knowledge | 700,944 | 1.009 (0.936–1.098) | 9.8% |
| Qwen3-8B | Ensemble (mean) | 774,077 | 1.114 (1.042–1.205) | 3.2% |
| Qwen3-8B | Ensemble + Knowledge (mean) | 785,303 | 1.130 (1.060–1.223) | 2.3% |
| Mistral-7B | Base | 187,464 | 1.000 | 47.4% |
| Mistral-7B | Knowledge | 158,896 | 0.848 (0.686–1.049) | 48.4% |
| Mistral-7B | Ensemble (mean) | 321,067 | 1.713 (1.390–2.104) | 39.8% |
| Mistral-7B | Ensemble (median) | 228,077 | 1.217 (0.945–1.556) | 47.9% |
| Mistral-7B | Ensemble + Knowledge (mean) | 176,729 | 0.943 (0.770–1.155) | 48.4% |
| Mistral-7B | Ensemble + Knowledge (median) | 160,570 | 0.857 (0.706–1.038) | 48.6% |
| GPT-5 nano (released) | Base | 664,364 | 1.000 | 14.5% |
| GPT-5 nano (released) | Knowledge | 565,912 | 0.852 (0.723–0.986) | 26.5% |
| GPT-5 nano (released) | Ensemble (mean) | 683,374 | 1.029 (0.972–1.134) | 11.6% |
| GPT-5 nano (released) | Ensemble + Knowledge (mean) | 512,208 | 0.771 (0.680–0.880) | 29.8% |

**World 2**

| Model | Setup | Cum. cases | Ratio to Base (95% CI) | Mean restriction |
|---|---|---:|---:|---:|
| Qwen3-8B | Base | 308,187 | 1.000 | 7.7% |
| Qwen3-8B | Knowledge | 305,294 | 0.991 (0.945–1.045) | 8.3% |
| Qwen3-8B | Ensemble (mean) | 338,981 | 1.100 (1.062–1.152) | 2.1% |
| Qwen3-8B | Ensemble + Knowledge (mean) | 341,590 | 1.108 (1.070–1.162) | 1.7% |
| Mistral-7B | Base | 145,078 | 1.000 | 34.3% |
| Mistral-7B | Knowledge | 122,722 | 0.846 (0.609–1.165) | 37.5% |
| Mistral-7B | Ensemble (mean) | 227,749 | 1.570 (1.328–1.965) | 21.3% |
| Mistral-7B | Ensemble (median) | 195,353 | 1.347 (1.129–1.698) | 26.5% |
| Mistral-7B | Ensemble + Knowledge (mean) | 144,775 | 0.998 (0.821–1.268) | 34.5% |
| Mistral-7B | Ensemble + Knowledge (median) | 157,474 | 1.085 (0.897–1.391) | 32.5% |
| GPT-5 nano (released) | Base | 322,166 | 1.000 | 5.6% |
| GPT-5 nano (released) | Knowledge | 269,905 | 0.838 (0.781–0.891) | 14.6% |
| GPT-5 nano (released) | Ensemble (mean) | 320,467 | 0.995 (0.973–1.021) | 6.1% |
| GPT-5 nano (released) | Ensemble + Knowledge (mean) | 268,665 | 0.834 (0.796–0.874) | 15.0% |

![Cases against restriction](figures/cases_vs_restriction.svg)

*Cumulative cases against mean restriction, one point per model × condition. The trade-off is the point: conditions are not ranked by cases alone.*

Full per-run results, intervals and reliability counts: `results_openweights/QWEN_RESULTS.md`, `results_openweights/MISTRAL_RESULTS.md`, `results_openweights/GPT5_NANO_REFERENCE.md`. The analysis set behind the findings (decision regressions for all three models, repeatability, reaction timing, forecast accuracy): `ANALYSIS.md`.

## A prediction tested at pilot scale (Qwen2.5-7B)

Before running a third model, we measured its ensemble members' answers in a single pilot run and wrote down a prediction: the median of the ten answers sat above their mean (+0.49 points over 48 decisions), so switching the aggregation rule from mean to median should raise restriction and lower cumulative cases. The prediction and the pass/fail rule were frozen before the main runs. The test then ran at pilot scale — 40 runs per arm, where the sample-size calculation from the first 10 runs said 71 per arm were needed to detect a 5% case reduction. That shortfall was a design error, recorded before the median arm ran, and the result is reported here as a pilot, not a settled test. Median vs mean: cases ratio 0.975 (95% CI 0.921–1.028), restriction difference +2.06 points (95% CI −1.08 to +5.29). Both contrasts point in the predicted direction; neither interval excludes no difference. By the frozen rule, the verdict is inconclusive. The premise also shrank: across the mean arm's 40 runs the median-minus-mean difference averaged +0.166 points (95% CI +0.100 to +0.232), about a third of the pilot run's estimate.

## How the runs were done

- Authors' code pinned at commit `65ce09ae2672b5a8591cf7b0664d8cc3ceccee98` (MIT). Prompts unchanged. No changes to the authors' files; an observe-only adapter logged every call (model, timing, token counts, parse outcome — no prompts, no decision values).
- Design per model: 2 worlds × 4 setups × 10 runs, seed 42, 365 days, decisions from week 6, memory of 5 past events (recency-weighted), temperature 1.0, population 1,000,000. The median setups reuse the same design with the authors' `--aggregation median` flag — Mistral only in the main design; the Qwen2.5 pilot above used the same flag.
- Both open models were served locally with vLLM in FP16 on Kaggle T4 ×2 (deviations D2/D3 in `DEVIATIONS.md`); total spend $0 for these runs. Mistral runs interrupted by serving crashes were rerun from day 0 — the authors' code writes output only at the end of a run, and the batch driver reruns any incomplete run (D3c).
- In the main design (Qwen3 and Mistral), the individual ensemble answers were not saved — the authors' code combines them in memory and writes only the combined value — so the spread among the ten members cannot be shown directly; the checks in `results_openweights/*_CHECKS.md` bound what can be recovered. For the Qwen2.5 pilot runs above, an extended adapter also logged each member answer.
- gpt-oss-20b was dropped before running: its MXFP4 weights need compute capability 80 and the T4 has 75.

## What this does not show

- **Small models, served in FP16 on T4.** Nothing here speaks to larger models, other families, or full-precision serving.
- **Qwen ran without thinking** (JSON-constrained output), while GPT-5 nano is a reasoning model; the comparison crosses that difference.
- **One noise stream (seed 42), 10 runs per cell.** Run-to-run variation here is LLM sampling only; a different seed stream could shift the intervals, and several effects (notably Knowledge for Mistral) are not resolvable at 10 runs.
- **The median was tested properly on Mistral only**, in this setup; the Qwen2.5 test above ran at pilot scale and was inconclusive. Nothing here shows the median helps other models.
- **In the main design (Qwen3 and Mistral), the individual ensemble answers were not saved**, so the mechanism behind the mean-vs-median difference there is inferred from decisions and outcomes, not observed member by member. Member answers were logged for the Qwen2.5 pilot runs.
- **Cases are the only outcome scored.** Restriction is costly — the prompt itself mentions economic cost — but no cost is scored, so "fewer cases" is not "better policy" without the restriction column beside it.
- **GPT-5 nano numbers come from the released files**, not our pipeline: released runs, cut to 365 days, model field not recorded, extended stopping rule truncated, files dated mid-2026.
- **gpt-oss-20b was dropped** (hardware limit above), so the main-design model set is two open models plus the released reference runs, with Qwen2.5-7B in the pilot-scale test above.

## Reproduce

Environment pins: Python 3.12; vLLM 0.11.0 and transformers 4.56.2 for serving; pandas 2.2.3 for the authors' code and the analysis. Model checkpoints and revisions are in `MODEL_SETUP.md`.

Serve (per model, inside the Kaggle kernel; the same endpoint the authors' code talks to via `OPENAI_BASE_URL`):

```
python -m vllm.entrypoints.openai.api_server --model <MODEL> --revision <REV> \
  --dtype float16 --tensor-parallel-size 2 --gpu-memory-utilization 0.85 \
  --max-model-len 4096 --port 8000 --served-model-name <MODEL>
```

Batch (authors' code, frozen flags; `OPENAI_BASE_URL=http://127.0.0.1:8000/v1`, LLM cache off):

```
python run_batch.py --runs 10 --steps 365 --max-steps 365 --seed 42 \
  --modes world1 world2 --knowledge both --agent-types base ensemble \
  --aggregations mean --memory-strategies recency --prompt-variants original \
  --knowledge-types standard --providers openai --model <MODEL> \
  --skip-analysis --skip-existing --jobs 1 --parallel-workers 2 --results-dir <RESULTS>
```

For the median arm: `--agent-types ensemble` and `--aggregations median`.

Analysis: `scripts/analysis.py` rebuilds `ANALYSIS.md`; `scripts/make_charts.py` rebuilds both charts (and asserts the GPT-5 nano reference values before drawing).

Not included: the per-call logs (`results_openweights/*_calls.jsonl`, about 46,000 calls in all), which the CHECKS files summarise, and the authors' repository, which `ANALYSIS.md` cites under `upstream/authors-repo/`. Clone the authors' code from the link in `DATA_SOURCES.md` to that path to rerun against it.

## Citation

Please cite Aoki & Ghaffarzadegan (2026) for the experiment and its code. To cite these reruns, see `CITATION.cff`.

## Licence

This repository's own code and text are MIT — see `LICENSE`. The authors' code is theirs, also MIT, with their notice preserved; provenance and licences for every input are in `DATA_SOURCES.md`.

## Files

- `README.md` — the findings, results tables and reproduction instructions.
- `ANALYSIS.md` — the analysis set behind the findings (decision regressions, repeatability, reaction timing, forecast accuracy, median runs).
- `DEVIATIONS.md` — every departure from the frozen design, numbered.
- `MODEL_SETUP.md` — exact model checkpoints, revisions and serving setups.
- `DATA_SOURCES.md` — where every input came from.
- `CITATION.cff` — how to cite this repository.
- `results_openweights/` — per-model results and checks summaries (Qwen3, Mistral, released GPT-5 nano reference).
- `figures/` — the two charts (SVG, with PNG copies).
- `adapter/` — the observe-only call-logging adapter used in the runs.
- `scripts/` — the analysis and chart scripts.
