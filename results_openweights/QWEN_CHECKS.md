# QWEN_CHECKS — checks on the Qwen3-8B Kaggle run (2026-11-29)

Checks only, no new runs. Data: `results_openweights/qwen3-8b/seed_42/` (80 runs) and
`results_openweights/qwen3-8b_calls.jsonl` (22,347 calls). Numbers and method only; no interpretation.

## What the recorded data contains (method basis)

- The adapter call log (`qwen3-8b_calls.jsonl`) records, per call: model, seconds, prompt/completion/total
  tokens, whether reasoning text was stripped, and a parse record (ok / missing key / out-of-range flags).
  It does **not** record prompts, response text, shutdown values, or any run/condition/week identifier.
  Parse records: 22,347 of 22,347 `ok: true`, with zero missing-key, out-of-range, negative-prediction or
  unreadable-JSON flags anywhere in the log.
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

Premise (measured): the model's raw shutdown outputs are integers. In the 1,920 single-agent decisions
(Base and Knowledge, where the recorded value is the raw single output), 100.00% are integer percents.
Consequence: a decision whose mean of 10 is a non-integer percent cannot have had 10 identical members,
and a decision whose mean is exactly 0% had all 10 members at 0 (values are non-negative).

Per-decision aggregated (mean) shutdown, in percent, over the 480 decisions of each cell:

| Cell | Mean | Median | Q1 | Q3 | Min | Max | Mean = 0% (all 10 provably 0) | Non-integer mean (members provably differ) | Integer mean (upper bound on all-10-identical) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| World 1 — Ensemble | 3.46 | 2.00 | 1.00 | 4.00 | 0.00 | 18.10 | 5.4% | 62.9% | 37.1% |
| World 1 — Ensemble+Knowledge | 2.49 | 2.00 | 1.00 | 3.20 | 0.00 | 14.10 | 9.8% | 56.5% | 43.5% |
| World 2 — Ensemble | 2.34 | 2.00 | 1.80 | 2.90 | 0.00 | 7.00 | 0.4% | 59.0% | 41.0% |
| World 2 — Ensemble+Knowledge | 1.83 | 1.90 | 1.10 | 2.10 | 0.00 | 7.60 | 0.6% | 62.9% | 37.1% |
| Pooled — Ensemble | 2.90 | 2.00 | 1.60 | 3.10 | 0.00 | 18.10 | 2.9% | 60.9% | 39.1% |
| Pooled — Ensemble+Knowledge | 2.16 | 2.00 | 1.10 | 2.40 | 0.00 | 14.10 | 5.2% | 59.7% | 40.3% |

So, pooled: for Ensemble, the share of decisions where all 10 values were identical lies between 2.9%
(provably identical, all zero) and 39.1% (integer means); at least 60.9% provably had differing members.
For Ensemble+Knowledge the bounds are 5.2% to 40.3%; at least 59.7% provably had differing members.
Consistency check: 99.9–100.0% of decision means have at most one decimal place in percent, as a mean of
10 integers must. Grouping individual call-log entries to decisions is not possible (the log carries no
run/condition/week fields and four runs executed in parallel), so no per-decision statistic beyond the
above can be recovered from the log.

## Check (c) — single-agent decisions at exactly 0%

From `detailed_steps.csv` decision rows (48 per run) in the Base and Knowledge conditions, where
`avg_shutdown_pct` is the single decision value:

| Cell | Decisions at 0% | Total decisions | Share |
|---|---:|---:|---:|
| World 1 — Base | 297 | 480 | 61.88% |
| World 1 — Knowledge | 256 | 480 | 53.33% |
| World 2 — Base | 177 | 480 | 36.88% |
| World 2 — Knowledge | 142 | 480 | 29.58% |
| **Pooled** | **872** | **1,920** | **45.42%** |
