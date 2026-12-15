# Model setup record (2026-11-26)

Exact served setups, verified from the Modal HF-cache volume snapshots (the revision directories actually downloaded and served) and cross-checked against the Hugging Face API on 2026-11-26.

| Model | HF ID | Revision (served) | Serving |
|---|---|---|---|
| Qwen3-8B | `Qwen/Qwen3-8B` | `b968826d9c46dd6066d109eabc6255188de91218` | Modal, L40S, vLLM 0.11.0, transformers 4.56.2 |
| gpt-oss-20b | `openai/gpt-oss-20b` | `6cee5e81ee83917806bbde320786a8fb61efebee` | Modal, L40S (Marlin FP4 fallback), vLLM 0.11.0 |
| Mistral-7B-Instruct-v0.3 | `mistralai/Mistral-7B-Instruct-v0.3` | `c170c708c41dac9275d15a8fff4eca08d52bab71` | Modal, L40S, vLLM 0.11.0 |

## Qwen3-8B: thinking effectively off — and why

Qwen3-8B is a hybrid-thinking model and nothing in our pipeline sets `enable_thinking` either way (the authors' client sends no chat-template kwargs; the model's template only forces an empty think block when `enable_thinking is false` is passed). Measured behaviour in the smoke run, though, is unambiguous: **no thinking text was produced**. Evidence: mean generation was 93 tokens per call (the JSON answer alone), and the adapter's reasoning-stripper fired **0 times in 48 calls** — there was no `<think>` content to strip. The mechanism: the authors' client requests `response_format: {"type": "json_object"}` on every call, and vLLM serves that with JSON-constrained decoding, so generation is a single JSON object from the first token and no think block can be emitted. Recorded as: Qwen3-8B ran with thinking **not exercised** (JSON-constrained), at the authors' default request shape — no change made by us.

## gpt-oss-20b: reasoning level

- Smoke run: model default (medium) — 1,509 completion tokens/call.
- Planned main runs: **`--reasoning-effort low`** (DEVIATIONS D1), after a dedicated low-reasoning smoke (gate: parse failures, tokens/call, non-degenerate weekly behaviour).
- **Note:** gpt-oss-20b was dropped before its main runs (its MXFP4 weights need compute capability 80; the T4 has 75), so no gpt-oss-20b results appear in this repository. Had it run, its results would have been at low reasoning effort, not the model's default, because the default's cost crossed the budget cap in projection.

## Mistral

`mistralai/Mistral-7B-Instruct-v0.3` exactly as tabled above — the v0.3 instruction release, not v0.1/v0.2 or the Ministral line. Non-reasoning model; no reasoning setting applies.
