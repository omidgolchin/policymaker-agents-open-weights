# Data sources

- **Authors' code:** https://github.com/goshiaoki/AI-Agents-as-Policymakers, commit `65ce09ae2672b5a8591cf7b0664d8cc3ceccee98` (HEAD of `main` at retrieval, 2026-11-25). Licence: MIT (the MIT notice is retained with any vendored code). Retrieved as the codeload tarball of that commit; the snapshot is not vendored in this repository.
- **Authors' results (reference):** the released seed-42 runs in the authors' repository (`results/seed_42/`), plain configuration, 8 conditions × 10 runs, truncated to 365 days — see `results_openweights/GPT5_NANO_REFERENCE.md`.
- **Paper:** Aoki, G. & Ghaffarzadegan, N. (2026). *AI Agents as Policymakers in Simulated Epidemics.* arXiv:2601.04245.
- **Models:** Qwen3-8B (Alibaba, Apache-2.0) and Mistral-7B-Instruct-v0.3 (Mistral AI, Apache-2.0) for the main design; Qwen2.5-7B-Instruct (Alibaba, Apache-2.0, revision `a09a35458c702b33eeacc393d103063234e8bc28`) for the pilot-scale test; gpt-oss-20b (OpenAI, Apache-2.0) was set up but dropped before running. Exact Hugging Face IDs and revisions for the main-design models are in `MODEL_SETUP.md`.
- **Compute:** Kaggle T4 ×2 (free quota) for all reported runs, vLLM OpenAI-compatible server in FP16 (see `DEVIATIONS.md`); Modal L40S for the initial smoke runs and the failed first serving route.
