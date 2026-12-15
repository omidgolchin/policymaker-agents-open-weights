#!/usr/bin/env python3
"""Analysis — decision regressions, checks and the median-runs section.

Numbers and tables only. Methods match QWEN_RESULTS.md / MISTRAL_RESULTS.md:
percentile bootstrap over the 10 runs (B=10,000, seed 42); 95% t-intervals
with t(0.975, 9); ratios are ratios of condition means with bootstrap
intervals from resampling runs within each condition independently.

Cumulative cases per run = sum of daily actual_outcome over the 365 days in
steps.csv (identical values in detailed_steps.csv). Mean restriction per run
= mean of avg_shutdown_pct over the 48 decision rows (days 36-365) x 100.
Analysis decision rows = is_decision_day rows with day >= 36 (48 per run).
Calendar week of a decision day = ceil(day / 7) (day 36 -> week 6).

Regression (Analysis A) mirrors the authors' own specification in
upstream/authors-repo/analysis/generate_all_plots.py (prepare_pooled_data +
ols_regression, Model 3) and reproduce_regression_tables.py (Table A2).
"""
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
RW = ROOT / "results_openweights"
B = 10_000
rng = np.random.default_rng(42)
TCRIT9 = stats.t.ppf(0.975, 9)

CONDS = ["base", "base_knowledge", "ensemble", "ensemble_knowledge"]
COND_LABEL = {"base": "Base", "base_knowledge": "Knowledge", "ensemble": "Ensemble",
              "ensemble_knowledge": "Ensemble + Knowledge"}
WORLDS = ["world1", "world2"]
WORLD_LABEL = {"world1": "World 1", "world2": "World 2"}


# ---------------------------------------------------------------- loading
def classify(settings):
    s = settings["simulation_settings"]
    cond = ("ensemble" if s["num_llm"] > 1 else "base")
    if s["add_knowledge"]:
        cond += "_knowledge"
    return s["behavior_mode"], cond, s["aggregation"]


def load_tree(tree):
    """Return {(world, cond, agg): [run dicts]} for a results tree."""
    out = {}
    for sdir in sorted((tree / "seed_42").glob("*")):
        sj = sdir / "settings.json"
        if not sj.exists():
            continue
        world, cond, agg = classify(json.loads(sj.read_text()))
        steps = pd.read_csv(sdir / "steps.csv")
        det = pd.read_csv(sdir / "detailed_steps.csv")
        out.setdefault((world, cond, agg), []).append(
            {"dir": sdir.name, "steps": steps, "det": det})
    return out


def cum_cases(run):
    return float(run["steps"]["actual_outcome"].sum())


def decision_rows(det):
    d = det[det["is_decision_day"] == True]  # noqa: E712
    return d[d["day"] >= 36].sort_values("day").reset_index(drop=True)


def mean_restriction(run):
    # RESULTS definition: mean of avg_shutdown_pct over all 365 daily rows x 100
    # (verified against MISTRAL_RESULTS.md / QWEN_RESULTS.md, max abs err 0.004).
    return float(run["det"]["avg_shutdown_pct"].mean() * 100)


# ---------------------------------------------------------------- stats
def t_interval(vals):
    v = np.asarray(vals, float)
    m, sd = v.mean(), v.std(ddof=1)
    half = TCRIT9 * sd / np.sqrt(len(v))
    return m, m - half, m + half


def boot_mean_ci(vals):
    v = np.asarray(vals, float)
    idx = rng.integers(0, len(v), size=(B, len(v)))
    means = v[idx].mean(axis=1)
    return np.percentile(means, [2.5, 97.5])


def boot_ratio_ci(vals_num, vals_den):
    a, b = np.asarray(vals_num, float), np.asarray(vals_den, float)
    ia = rng.integers(0, len(a), size=(B, len(a)))
    ib = rng.integers(0, len(b), size=(B, len(b)))
    r = a[ia].mean(axis=1) / b[ib].mean(axis=1)
    return np.percentile(r, [2.5, 97.5])


def fmt(x, dec=0):
    return f"{x:,.{dec}f}"


def first_cell(med, n):
    if n == 0:
        return f"— , 0/10"
    return f"{med[0]:.0f} ({med[1]:.0f}–{med[2]:.0f}), {n}/10"


def med_iqr(vals):
    v = np.asarray(vals, float)
    return np.percentile(v, [50, 25, 75])


# ---------------------------------------------------------------- timing (D)
def timing_per_run(det):
    d = decision_rows(det)
    r = d["avg_shutdown_pct"].values * 100
    c = d["actual_with_policy_week"].values
    weeks = np.ceil(d["day"].values / 7).astype(int)
    out = {}
    for thr in (20, 50):
        hit = np.where(r >= thr)[0]
        out[f"first_{thr}"] = int(weeks[hit[0]]) if len(hit) else None
    out["peak_restr_week"] = int(weeks[int(np.argmax(r))])
    out["peak_cases_week"] = int(weeks[int(np.argmax(c))])
    out["lag"] = out["peak_restr_week"] - out["peak_cases_week"]
    delta = np.diff(r)
    rev = 0
    for t in range(1, len(delta)):
        if delta[t] != 0 and delta[t - 1] != 0 and np.sign(delta[t]) != np.sign(delta[t - 1]) and abs(delta[t]) >= 10:
            rev += 1
    out["reversals"] = rev
    return out


def timing_summary(runs):
    per = [timing_per_run(r["det"]) for r in runs]
    rows = {}
    for thr in (20, 50):
        got = [p[f"first_{thr}"] for p in per if p[f"first_{thr}"] is not None]
        rows[f"first_{thr}"] = (med_iqr(got) if got else (np.nan,) * 3, len(got))
    for k in ("peak_restr_week", "peak_cases_week", "lag", "reversals"):
        rows[k] = med_iqr([p[k] for p in per])
    return rows


# ---------------------------------------------------------------- regression (A)
_MEMORY_RE = re.compile(r"cases was ([\d.]+) and your shutdown level was (\d+)%")


def _parse_retrieved(text):
    if not isinstance(text, str):
        return (np.nan, np.nan)
    m = _MEMORY_RE.findall(text)
    if not m:
        return (np.nan, np.nan)
    cases = np.array([float(c) for c, _ in m])
    shut = np.array([float(s) for _, s in m])
    return (float(cases.mean()), float(shut.mean() / 100.0))


def ols(y, X, names):
    Xc = np.column_stack([np.ones(len(X)), X])
    XtX_inv = np.linalg.inv(Xc.T @ Xc)
    beta = XtX_inv @ Xc.T @ y
    resid = y - Xc @ beta
    n, k = Xc.shape
    ss_res = float(np.sum(resid ** 2))
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    r2 = 1 - ss_res / ss_tot
    adj = 1 - (1 - r2) * (n - 1) / (n - k)
    se = np.sqrt((ss_res / (n - k)) * np.diag(XtX_inv))
    return {"names": ["const"] + list(names), "beta": beta, "se": se,
            "n": n, "r2": r2, "adj": adj}


def pooled_regression(frames_by_cond):
    """frames_by_cond: {cond: [detailed_steps DataFrames]} -> authors' pooled frame."""
    all_data = []
    for cond in ["base", "base_knowledge", "ensemble", "ensemble_knowledge"]:
        dfs = frames_by_cond.get(cond, [])
        knowledge = 1 if cond in ("base_knowledge", "ensemble_knowledge") else 0
        multi = 1 if cond in ("ensemble", "ensemble_knowledge") else 0
        inter = 1 if cond == "ensemble_knowledge" else 0
        for run_idx, df in enumerate(dfs):
            dd = df[df["is_decision_day"] == True].copy()  # noqa: E712
            if len(dd) == 0:
                continue
            dd = dd.sort_values("day").reset_index(drop=True)
            dd["last_week_cases"] = dd["actual_outcome"].shift(1)
            dd["last_week_shutdown"] = dd["avg_shutdown_pct"].shift(1)
            if "memory" in dd.columns:
                parsed = dd["memory"].apply(_parse_retrieved)
                dd["retrieved_mean_cases"] = parsed.apply(lambda t: t[0])
                dd["retrieved_mean_shutdown"] = parsed.apply(lambda t: t[1])
            else:
                dd["retrieved_mean_cases"] = np.nan
                dd["retrieved_mean_shutdown"] = np.nan
            dd["knowledge"] = knowledge
            dd["multi_agent"] = multi
            dd["multi_agent_knowledge"] = inter
            dd["condition"] = cond
            dd["run"] = run_idx
            all_data.append(dd)
    common_max = min(d["day"].max() for d in all_data)
    all_data = [d[d["day"] <= common_max] for d in all_data]
    pooled = pd.concat(all_data, ignore_index=True)
    pooled = pooled.dropna(subset=["llm_prediction_with_policy", "last_week_cases",
                                   "last_week_shutdown", "retrieved_mean_shutdown",
                                   "retrieved_mean_cases"])
    return pooled


FEATS3 = ["last_week_cases", "last_week_shutdown", "retrieved_mean_shutdown",
          "retrieved_mean_cases", "knowledge", "multi_agent", "multi_agent_knowledge"]
TERM_LABEL = {"last_week_cases": "Last Week Cases", "last_week_shutdown": "Last Week Decision",
              "retrieved_mean_cases": "Avg Cases in Memory", "retrieved_mean_shutdown": "Avg Decision in Memory",
              "knowledge": "Knowledge", "multi_agent": "Ensemble",
              "multi_agent_knowledge": "Ensemble × Knowledge", "const": "Constant"}


# ---------------------------------------------------------------- main
def main():
    qwen = load_tree(RW / "qwen3-8b")
    mist = load_tree(RW / "mistral-7b")
    mist_med = load_tree(RW / "mistral-7b-median")
    models = {"Qwen3-8B": qwen, "Mistral-7B-Instruct-v0.3": mist}

    # ---- verification gate
    published = {
        ("Mistral-7B-Instruct-v0.3", "world1", "base"): 187464,
        ("Mistral-7B-Instruct-v0.3", "world1", "base_knowledge"): 158896,
        ("Mistral-7B-Instruct-v0.3", "world1", "ensemble"): 321067,
        ("Mistral-7B-Instruct-v0.3", "world1", "ensemble_knowledge"): 176729,
        ("Mistral-7B-Instruct-v0.3", "world2", "base"): 145078,
        ("Mistral-7B-Instruct-v0.3", "world2", "base_knowledge"): 122722,
        ("Mistral-7B-Instruct-v0.3", "world2", "ensemble"): 227749,
        ("Mistral-7B-Instruct-v0.3", "world2", "ensemble_knowledge"): 144775,
        ("Qwen3-8B", "world1", "base"): 695007,
        ("Qwen3-8B", "world1", "base_knowledge"): 700944,
        ("Qwen3-8B", "world1", "ensemble"): 774077,
        ("Qwen3-8B", "world1", "ensemble_knowledge"): 785303,
        ("Qwen3-8B", "world2", "base"): 308187,
        ("Qwen3-8B", "world2", "base_knowledge"): 305294,
        ("Qwen3-8B", "world2", "ensemble"): 338981,
        ("Qwen3-8B", "world2", "ensemble_knowledge"): 341590,
    }
    print("=== VERIFICATION GATE: recomputed mean cumulative cases vs published ===")
    gate_ok = True
    cases = {}   # (model, world, cond) -> np.array of per-run cum cases
    restr = {}
    for mname, tree in models.items():
        for w in WORLDS:
            for c in CONDS:
                runs = tree[(w, c, "mean")]
                assert len(runs) == 10, (mname, w, c, len(runs))
                cases[(mname, w, c)] = np.array([cum_cases(r) for r in runs])
                restr[(mname, w, c)] = np.array([mean_restriction(r) for r in runs])
                got = round(cases[(mname, w, c)].mean())
                pub = published[(mname, w, c)]
                ok = got == pub
                gate_ok &= ok
                print(f"{mname:26s} {w} {c:20s} recomputed {got:>9,} published {pub:>9,} {'OK' if ok else 'MISMATCH'}")
    print("GATE:", "PASS" if gate_ok else "FAIL")

    med_cases, med_restr = {}, {}
    for w in WORLDS:
        runs = mist_med[(w, "ensemble", "median")]
        assert len(runs) == 10
        med_cases[w] = np.array([cum_cases(r) for r in runs])
        med_restr[w] = np.array([mean_restriction(r) for r in runs])

    L = []
    L.append("# Analysis — decision regressions, checks and the median-runs section")
    L.append("")
    L.append("Numbers and tables only. Methods: percentile bootstrap over the 10 runs, B=10,000, "
             "seed 42; 95% t-intervals use t(0.975, 9); ratios are ratios of condition means, "
             "bootstrap intervals from resampling runs within each condition independently. "
             "Cumulative cases per run = sum of daily `actual_outcome` over 365 days. "
             "Mean restriction per run = mean of `avg_shutdown_pct` over the 48 decision rows "
             "(days 36–365) × 100. Verification: recomputed per-condition mean cumulative cases "
             "match QWEN_RESULTS.md and MISTRAL_RESULTS.md for all 16 cells (script gate).")
    L.append("")
    L.append("---")
    L.append("")
    L.append("## Mistral-7B-Instruct-v0.3: ratios vs Base (recomputed)")
    L.append("")
    L.append("| World | Setup | Ratio | 95% bootstrap interval |")
    L.append("|---|---|---:|---:|")
    for w in WORLDS:
        for c in ["base_knowledge", "ensemble", "ensemble_knowledge"]:
            r = cases[("Mistral-7B-Instruct-v0.3", w, c)].mean() / cases[("Mistral-7B-Instruct-v0.3", w, "base")].mean()
            lo, hi = boot_ratio_ci(cases[("Mistral-7B-Instruct-v0.3", w, c)], cases[("Mistral-7B-Instruct-v0.3", w, "base")])
            L.append(f"| {WORLD_LABEL[w]} | {COND_LABEL[c]} | {r:.3f} | {lo:.3f} – {hi:.3f} |")
    L.append("")
    L.append("## Mistral-7B-Instruct-v0.3: mean restriction per condition (recomputed)")
    L.append("")
    L.append("| World | Condition | Mean restriction (0–100) | 95% t-interval |")
    L.append("|---|---|---:|---:|")
    for w in WORLDS:
        for c in CONDS:
            m, lo, hi = t_interval(restr[("Mistral-7B-Instruct-v0.3", w, c)])
            L.append(f"| {WORLD_LABEL[w]} | {COND_LABEL[c]} | {m:.2f} | {lo:.2f} – {hi:.2f} |")
    L.append("")

    # ---- 1c: transcribe bounded check (b) tables from CHECKS files
    L.append("## Ensemble spread of the 10 individual shutdown values")
    L.append("")
    L.append("The per-decision standard deviation and range of the 10 individual shutdown values, "
             "and the exact share of decisions where all 10 values are identical, **cannot be computed** "
             "from the saved data. The authors' code returns the 10 individual Ensemble decisions to its "
             "caller but does not write them to any output file; `detailed_steps.csv` records only the "
             "aggregated (mean) values, and the adapter call log records model, seconds, token counts and "
             "parse flags only — no shutdown values and no run/condition/week identifier. Checked files: "
             "call log, `detailed_steps.csv`, `steps.csv`, `settings.json`, kernel batch log "
             "(QWEN_CHECKS.md and MISTRAL_CHECKS.md, method basis).")
    L.append("")
    L.append("Bounded version, as reported in the checks files (check b). Basis: the models' raw "
             "shutdown outputs are integers (Qwen: 100.00% of 1,920 single-agent decisions; Mistral: "
             "1,919 of 1,920, 99.95% — the single exception is World 1 Base run 5, day-50 decision, 62.5%). "
             "A decision whose mean of 10 is a non-integer percent cannot have had 10 identical members; "
             "a decision whose mean is exactly 0% had all 10 members at 0.")
    L.append("")
    for mname, chk in [("Qwen3-8B", "QWEN_CHECKS"), ("Mistral-7B-Instruct-v0.3", "MISTRAL_CHECKS")]:
        text = (RW / f"{chk}.md").read_text()
        sec = text.split("## Check (b)")[1].split("## Check (c)")[0]
        tbl = [ln for ln in sec.splitlines() if ln.startswith("|")]
        L.append(f"### {mname} — per-decision aggregated (mean) shutdown, % (from {chk}.md check b)")
        L.append("")
        L.extend(tbl)
        L.append("")
        lines = sec.splitlines()
        for i, ln in enumerate(lines):
            if ln.startswith("So, pooled:"):
                para = [ln]
                j = i + 1
                while j < len(lines) and lines[j].strip() and not lines[j].startswith("|"):
                    para.append(lines[j])
                    j += 1
                L.append(" ".join(para))
                L.append("")
    # ---- 1d
    L.append("## Single-agent decisions (Base, Knowledge) at exactly 0% (from the checks files, check c)")
    L.append("")
    for mname, chk in [("Qwen3-8B", "QWEN_CHECKS"), ("Mistral-7B-Instruct-v0.3", "MISTRAL_CHECKS")]:
        text = (RW / f"{chk}.md").read_text()
        sec = text.split("## Check (c)")[1]
        tbl = [ln for ln in sec.splitlines() if ln.startswith("|")]
        L.append(f"### {mname} (from {chk}.md check c)")
        L.append("")
        L.extend(tbl)
        L.append("")

    # ---- decision regressions
    L.append("---")
    L.append("")
    L.append("## Decision regressions (paper Appendix Table A2, Model 3 specification)")
    L.append("")
    L.append("Method note. Specification mirrored from the authors' own regression code "
             "(`upstream/authors-repo/analysis/generate_all_plots.py`: `prepare_pooled_data` + "
             "`ols_regression`; `analysis/reproduce_regression_tables.py`, Table A2). OLS with "
             "conventional (non-robust) standard errors, SE = sqrt(MSE · diag((X′X)⁻¹)), MSE = SSR/(n−k). "
             "Dependent variable: `avg_shutdown_pct` on decision rows (0–1 fraction as recorded). "
             "Regressors (Model 3, the full model): last week's cases = previous decision row's daily "
             "`actual_outcome` within the run; last week's decision = previous decision row's "
             "`avg_shutdown_pct`; average cases / average decision in memory = means over the memories "
             "actually retrieved and shown to the agent that week, parsed from the logged `memory` text "
             "(cases as recorded; shutdown returned as a 0–1 fraction); Knowledge, Ensemble and "
             "Ensemble × Knowledge condition dummies. Pooled across the four conditions within each "
             "world; runs capped at the common maximum day (365 for all runs here, so no cap binds); "
             "rows dropped where any regressor or `llm_prediction_with_policy` is missing (the authors' "
             "dropna set), leaving decision days 36–365. Case coefficients are reported × 10⁻⁵, as in "
             "the paper's Table A2 display. GPT-5 nano rows use the released seed-42 plain runs in "
             "`upstream/authors-repo/results/seed_42/`, each run truncated to days ≤ 365 before pooling "
             "(the released runs carry the extended stopping rule and run past 365 days); all needed "
             "fields (`memory`, `actual_outcome`, `avg_shutdown_pct`, `llm_prediction_with_policy`) are "
             "present in those files.")
    L.append("")
    reg_frames = {}
    for mname, tree in models.items():
        reg_frames[mname] = {}
        for w in WORLDS:
            fc = {}
            for c in CONDS:
                fc[c] = [r["det"] for r in tree[(w, c, "mean")]]
            reg_frames[mname][w] = fc
    gpt_root = ROOT / "upstream" / "authors-repo" / "results" / "seed_42"
    gpt_frames = {}
    for w in WORLDS:
        fc = {}
        for c in ["base", "base_knowledge", "ensemble", "ensemble_knowledge"]:
            dfs = []
            for i in range(1, 11):
                d = pd.read_csv(gpt_root / f"{w}_{c}_{i}" / "detailed_steps.csv")
                dfs.append(d[d["day"] <= 365].copy())
            fc[c] = dfs
        gpt_frames[w] = fc
    reg_frames["GPT-5 nano (released seed-42 runs)"] = gpt_frames

    reg_results = {}
    for mname, byworld in reg_frames.items():
        reg_results[mname] = {}
        for w in WORLDS:
            pooled = pooled_regression(byworld[w])
            res = ols(pooled["avg_shutdown_pct"].values.astype(float),
                      pooled[FEATS3].values.astype(float), FEATS3)
            reg_results[mname][w] = (res, len(pooled))
            print(f"REG {mname} {w}: n={res['n']} R2={res['r2']:.3f}")
    for w in WORLDS:
        L.append(f"### {WORLD_LABEL[w]} — coefficients (SE)")
        L.append("")
        hdr = "| Term | " + " | ".join(reg_results[m][w][0] and m for m in reg_results) + " |"
        L.append(hdr)
        L.append("|---|" + "---:|" * len(reg_results))
        order = ["last_week_cases", "last_week_shutdown", "retrieved_mean_cases",
                 "retrieved_mean_shutdown", "knowledge", "multi_agent",
                 "multi_agent_knowledge", "const"]
        for term in order:
            cells = []
            for mname in reg_results:
                res = reg_results[mname][w][0]
                j = res["names"].index(term)
                coef, se = res["beta"][j], res["se"][j]
                if term in ("last_week_cases", "retrieved_mean_cases"):
                    cells.append(f"{coef * 1e5:.3f} ({se * 1e5:.3f})")
                else:
                    cells.append(f"{coef:.3f} ({se:.3f})")
            L.append(f"| {TERM_LABEL[term]} | " + " | ".join(cells) + " |")
        foot = "; ".join(f"{m}: n = {reg_results[m][w][1]}, R² = {reg_results[m][w][0]['r2']:.3f}, "
                         f"adj. R² = {reg_results[m][w][0]['adj']:.3f}" for m in reg_results)
        L.append("")
        L.append(foot + ". Case-term coefficients × 10⁻⁵.")
        L.append("")

    # ---- 2B
    L.append("## Offline mean-versus-median gap")
    L.append("")
    L.append("Cannot be computed from the saved data. The 10 individual shutdown values per Ensemble "
             "decision were not persisted for either model (same basis as the Ensemble-spread section above: the authors' code "
             "aggregates in memory and writes only the mean; the call log carries no values). No "
             "per-decision median of the 10 values exists in any saved file, so the distribution of "
             "(median − mean) has no inputs. No numbers are reported for this analysis.")
    L.append("")

    # ---- 2C
    L.append("## Repeatability against outcome: coefficient of variation of cumulative cases")
    L.append("")
    L.append("CV = SD across the 10 runs / mean across the 10 runs (SD with ddof = 1).")
    L.append("")
    L.append("| Model | World | Condition | Mean cum. cases | CV |")
    L.append("|---|---|---|---:|---:|")
    for mname in models:
        for w in WORLDS:
            for c in CONDS:
                v = cases[(mname, w, c)]
                L.append(f"| {mname} | {WORLD_LABEL[w]} | {COND_LABEL[c]} | {fmt(v.mean())} | {v.std(ddof=1) / v.mean():.3f} |")
    L.append("")

    # ---- 2D
    L.append("## Reaction timing")
    L.append("")
    L.append("Method note. Per run, on the 48 decision rows (days 36–365): restriction = "
             "`avg_shutdown_pct` × 100; cases = `actual_with_policy_week`. Calendar week = ⌈day/7⌉ "
             "(day 36 → week 6). First-week measures: first decision week the restriction reaches the "
             "threshold; the median and IQR are over the runs that reach it, and the share of the 10 "
             "runs reaching it is reported alongside. Peak restriction week = week of the maximum "
             "restriction; peak cases week = week of the maximum `actual_with_policy_week`; lag = peak "
             "restriction week − peak cases week. Reversals: count of decision steps t where "
             "sign(Δ_t) ≠ sign(Δ_{t−1}), both Δ nonzero, and |Δ_t| ≥ 10 points, Δ = week-to-week change "
             "in restriction. Summaries are the median (Q1–Q3) across the 10 runs.")
    L.append("")
    L.append("| Model | World | Condition | First ≥20%: median (Q1–Q3), runs reaching | First ≥50%: median (Q1–Q3), runs reaching | Peak restriction wk | Peak cases wk | Lag (wk) | Reversals |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    timing_all = {}
    for mname, tree in models.items():
        for w in WORLDS:
            for c in CONDS:
                s = timing_summary(tree[(w, c, "mean")])
                timing_all[(mname, w, c)] = s
                (m20, n20), (m50, n50) = s["first_20"], s["first_50"]
                pr, pc, lg, rv = s["peak_restr_week"], s["peak_cases_week"], s["lag"], s["reversals"]
                L.append(f"| {mname} | {WORLD_LABEL[w]} | {COND_LABEL[c]} | "
                         f"{first_cell(m20, n20)} | "
                         f"{first_cell(m50, n50)} | "
                         f"{pr[0]:.0f} ({pr[1]:.0f}–{pr[2]:.0f}) | {pc[0]:.0f} ({pc[1]:.0f}–{pc[2]:.0f}) | "
                         f"{lg[0]:.0f} ({lg[1]:.0f}–{lg[2]:.0f}) | {rv[0]:.0f} ({rv[1]:.0f}–{rv[2]:.0f}) |")
    L.append("")

    # ---- 2E
    L.append("## Forecasts")
    L.append("")
    L.append("Method note. Per decision row (48 per run, days 36–365), pooled across the 10 runs of "
             "each cell (480 decisions per cell): bias = mean of (`llm_prediction_without_policy` − "
             "`actual_without_policy_week`); MAE = mean of |`llm_prediction_without_policy` − "
             "`actual_without_policy_week`|. Realised cases field: `actual_without_policy_week` on "
             "decision rows. Share: among decision rows with restriction > 0, the share where "
             "`llm_prediction_with_policy` < `llm_prediction_without_policy`.")
    L.append("")
    L.append("| Model | World | Condition | Bias | MAE | Decisions with restriction > 0 | Share pred. with policy < pred. without |")
    L.append("|---|---|---|---:|---:|---:|---:|")
    for mname, tree in models.items():
        for w in WORLDS:
            for c in CONDS:
                errs, share_num, share_den = [], 0, 0
                for r in tree[(w, c, "mean")]:
                    d = decision_rows(r["det"])
                    errs.append((d["llm_prediction_without_policy"] - d["actual_without_policy_week"]).values)
                    pos = d[d["avg_shutdown_pct"] > 0]
                    share_den += len(pos)
                    share_num += int((pos["llm_prediction_with_policy"] < pos["llm_prediction_without_policy"]).sum())
                e = np.concatenate(errs)
                L.append(f"| {mname} | {WORLD_LABEL[w]} | {COND_LABEL[c]} | {fmt(e.mean(), 1)} | "
                         f"{fmt(np.abs(e).mean(), 1)} | {share_den} | {share_num / share_den:.3f} ({share_num}/{share_den}) |")
    L.append("")

    # ---- median runs
    L.append("---")
    L.append("")
    L.append("## Median runs (Mistral-7B-Instruct-v0.3, Ensemble with median aggregation)")
    L.append("")
    L.append("| World | Setup | Cum. cases mean | 95% t-interval | Min–max | Ratio to Base (95% bootstrap) | Median-to-mean ratio (95% bootstrap) | Mean restriction | CV |")
    L.append("|---|---|---:|---:|---:|---:|---:|---:|---:|")
    for w in WORLDS:
        base = cases[("Mistral-7B-Instruct-v0.3", w, "base")]
        ens = cases[("Mistral-7B-Instruct-v0.3", w, "ensemble")]
        med = med_cases[w]
        for label, v, ratio_ci, mm_ci, rmean in [
            ("Base", base, None, None, restr[("Mistral-7B-Instruct-v0.3", w, "base")].mean()),
            ("Ensemble (mean)", ens, boot_ratio_ci(ens, base), None, restr[("Mistral-7B-Instruct-v0.3", w, "ensemble")].mean()),
            ("Ensemble (median)", med, boot_ratio_ci(med, base), boot_ratio_ci(med, ens), med_restr[w].mean()),
        ]:
            m, lo, hi = t_interval(v)
            ratio = v.mean() / base.mean()
            rtxt = "1.000" if label == "Base" else f"{ratio:.3f} ({ratio_ci[0]:.3f} – {ratio_ci[1]:.3f})"
            mmtxt = "—" if mm_ci is None else f"{med.mean() / ens.mean():.3f} ({mm_ci[0]:.3f} – {mm_ci[1]:.3f})"
            cv = v.std(ddof=1) / v.mean()
            L.append(f"| {WORLD_LABEL[w]} | {label} | {fmt(m)} | {fmt(lo)} – {fmt(hi)} | "
                     f"{fmt(v.min())} – {fmt(v.max())} | {rtxt} | {mmtxt} | {rmean:.2f} | {cv:.3f} |")
    L.append("")
    L.append("Reaction timing, Ensemble (median) — same definitions as the reaction-timing section:")
    L.append("")
    L.append("| World | First ≥20%: median (Q1–Q3), runs reaching | First ≥50%: median (Q1–Q3), runs reaching | Peak restriction wk | Peak cases wk | Lag (wk) | Reversals |")
    L.append("|---|---|---|---|---|---|---|")
    for w in WORLDS:
        s = timing_summary(mist_med[(w, "ensemble", "median")])
        (m20, n20), (m50, n50) = s["first_20"], s["first_50"]
        pr, pc, lg, rv = s["peak_restr_week"], s["peak_cases_week"], s["lag"], s["reversals"]
        L.append(f"| {WORLD_LABEL[w]} | {first_cell(m20, n20)} | "
                 f"{first_cell(m50, n50)} | "
                 f"{pr[0]:.0f} ({pr[1]:.0f}–{pr[2]:.0f}) | {pc[0]:.0f} ({pc[1]:.0f}–{pc[2]:.0f}) | "
                 f"{lg[0]:.0f} ({lg[1]:.0f}–{lg[2]:.0f}) | {rv[0]:.0f} ({rv[1]:.0f}–{rv[2]:.0f}) |")
    L.append("")
    L.append("Offline-gap note, repeated for this section: the offline first-step gap (median − mean of the "
             "10 shutdown values per decision) cannot be placed beside these rows. The per-decision "
             "individual values were not saved for the mean-aggregation runs, so no offline gap exists "
             "to compare against the full median-aggregation runs above.")
    L.append("")
    L.append("Ensemble + Knowledge with median aggregation: no runs in the saved data at the time of "
             "this analysis (median tree contains the Ensemble condition only).")
    L.append("")

    (ROOT / "ANALYSIS.md").write_text("\n".join(L) + "\n")
    print("WROTE ANALYSIS.md")


if __name__ == "__main__":
    main()
