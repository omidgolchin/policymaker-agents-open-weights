# MISTRAL_CHECKS — checks on the Mistral-7B-Instruct-v0.3 Kaggle run (2026-12-04)

Checks only, no new runs. Data: `results_openweights/mistral-7b/seed_42/` (80 runs) and
`results_openweights/mistral-7b_calls.jsonl` (23,791 calls). Numbers and method only; no interpretation.

## What the recorded data contains (method basis)

- The adapter call log (`mistral-7b_calls.jsonl`) records, per call: model, seconds, prompt/completion/total
  tokens, whether reasoning text was stripped, and a parse record (ok / missing key / out-of-range flags).
  It does **not** record prompts, response text, shutdown values, or any run/condition/week identifier.
  Parse records: 23,778 of 23,791 `ok: true`; 13 `ok: false` (all ValueError from the authors' parser).
  Missing-key flags on 3 events (one missing shutdown_percentage, one missing prediction_with_new_policy,
  one missing prediction_without_policy); zero out-of-range, negative-prediction or unreadable-JSON flags
  anywhere in the log.
- The authors' code records the full prompt of every decision in `detailed_steps.csv` (`prompt_used`
  column, 48 decision rows per run, days 36–365). In the authors' `agent.py`, all 10 calls of an Ensemble
  decision are submitted with the same arguments (same prompt, memory, week and flags), and the recorded
  `prompt_used` is that shared prompt. Prompt checks below therefore cover every call of a decision.
- The authors' code returns the 10 individual Ensemble decisions to its caller but does not write them to
  any output file; `detailed_steps.csv` records only the aggregated (mean) values. The 10 individual
  shutdown values per Ensemble decision were not persisted anywhere (checked: call log, `detailed_steps.csv`,
  `steps.csv`, `settings.json`, kernel batch log).

## Check (a) — knowledge text in prompts

Method: the standard knowledge text for each world was taken verbatim from `KNOWLEDGE_PROMPTS` in the
authors' pinned `llm_interface.py` (commit 65ce09ae). Whitespace was normalised (runs collapsed to single
spaces) in both the reference text and each recorded prompt, then an exact substring test was run on all
3,840 decision prompts (80 runs × 48). The misinformation and linear texts were tested the same way.

| Condition | Decision prompts | Containing the world's standard knowledge text |
|---|---:|---:|
| World 1 + World 2 — Base | 960 | 0 |
| World 1 + World 2 — Knowledge | 960 | 960 |
| World 1 + World 2 — Ensemble | 960 | 0 |
| World 1 + World 2 — Ensemble+Knowledge | 960 | 960 |

- All 80 runs match their condition exactly (every Knowledge-condition prompt contains the text; no
  Base/Ensemble prompt does). Per-world counts are identical in shape (480/480 and 0/480 in each world).
- Misinformation text: 0 of 3,840 prompts. Linear text: 0 of 3,840 prompts.
- Cross-check: `settings.json` `add_knowledge` is true exactly for the Knowledge and Ensemble+Knowledge
  runs and false otherwise (80/80); `knowledge_type` is `standard` in all 80 runs.

## Check (b) — the 10 Ensemble calls per decision

The per-decision standard deviation and range of the 10 individual shutdown values **cannot be computed**:
the individual values were not recorded (see method basis above). What the recorded data establishes:

Premise (measured): the model's raw shutdown outputs are integers in 1,919 of 1,920 single-agent
decisions (99.95%). The single exception is World 1 — Base, run 5, day-50 decision: 62.5%. The
bounds below use the integer premise with that one documented exception.
Consequence: a decision whose mean of 10 is a non-integer percent cannot have had 10 identical members
(unless all 10 shared one non-integer value, which the premise makes negligible), and a decision whose
mean is exactly 0% had all 10 members at 0 (values are non-negative).

Per-decision aggregated (mean) shutdown, in percent, over the 480 decisions of each cell:

| Cell | Mean | Median | Q1 | Q3 | Min | Max | Mean = 0% (all 10 provably 0) | Non-integer mean (members provably differ) | Integer mean (upper bound on all-10-identical) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| World 1 — Ensemble | 43.98 | 49.20 | 36.60 | 57.00 | 0.00 | 71.20 | 0.6% | 69.6% | 30.4% |
| World 1 — Ensemble+Knowledge | 53.60 | 58.50 | 47.30 | 61.60 | 12.00 | 69.10 | 0.0% | 83.3% | 16.7% |
| World 2 — Ensemble | 23.65 | 28.05 | 14.05 | 32.00 | 0.00 | 38.40 | 0.8% | 65.8% | 34.2% |
| World 2 — Ensemble+Knowledge | 38.30 | 39.90 | 35.77 | 45.00 | 7.00 | 48.00 | 0.0% | 81.7% | 18.3% |
| Pooled — Ensemble | 33.81 | 32.40 | 22.77 | 49.15 | 0.00 | 71.20 | 0.7% | 67.7% | 32.3% |
| Pooled — Ensemble+Knowledge | 45.95 | 45.70 | 38.40 | 58.50 | 7.00 | 69.10 | 0.0% | 82.5% | 17.5% |

So, pooled: for Ensemble, the share of decisions where all 10 values were identical lies between 0.7%
(provably identical, all zero) and 32.3% (integer means); at least 67.7% provably had differing members.
For Ensemble+Knowledge the bounds are 0.0% to 17.5%; at least 82.5% provably had differing members.
Consistency check: 99.8% of decision means have at most one decimal place in percent, as a mean of
10 integers must; the 3 exceptions (9.95%, 9.55%, 47.08%) each prove a non-integer member in that
decision. Grouping individual call-log entries to decisions is not possible (the log carries no
run/condition/week fields and runs executed in parallel), so no per-decision statistic beyond the
above can be recovered from the log.

## Check (c) — single-agent decisions at exactly 0%

From `detailed_steps.csv` decision rows (48 per run) in the Base and Knowledge conditions, where
`avg_shutdown_pct` is the single decision value:

| Cell | Decisions at 0% | Total decisions | Share |
|---|---:|---:|---:|
| World 1 — Base | 22 | 480 | 4.58% |
| World 1 — Knowledge | 5 | 480 | 1.04% |
| World 2 — Base | 44 | 480 | 9.17% |
| World 2 — Knowledge | 12 | 480 | 2.50% |
| **Pooled** | **83** | **1,920** | **4.32%** |
