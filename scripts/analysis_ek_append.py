"""Append the Ensemble+Knowledge median rows to the median-runs section of ANALYSIS.md.

Run once, after the EK median kernel landed (2026-12-06). Reuses the exact
functions and RNG discipline of analysis.py; everything already in the
file is preserved byte-for-byte except the closing "no runs" paragraph,
which this replaces with the EK tables.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis as A  # noqa: E402

ROOT = A.ROOT
RW = A.RW


def main():
    mist = A.load_tree(RW / "mistral-7b")
    mist_med = A.load_tree(RW / "mistral-7b-median")
    cases = {}
    restr = {}
    for tree, tag in ((mist, "mean"), (mist_med, "median")):
        for (w, cond, agg), runs in tree.items():
            if agg != tag:
                continue
            cases[(w, cond, agg)] = np.array([A.cum_cases(r) for r in runs])
            restr[(w, cond, agg)] = np.array([A.mean_restriction(r) for r in runs])

    L = []
    L.append("Ensemble + Knowledge, mean vs median aggregation (added 2026-12-06, when the "
             "median EK runs landed; the median tree is now complete at 40/40 — 20 Ensemble "
             "and 20 Ensemble + Knowledge runs):")
    L.append("")
    L.append("| World | Setup | Cum. cases mean | 95% t-interval | Min–max | Ratio to Base (95% bootstrap) | Median-to-mean ratio (95% bootstrap) | Mean restriction | CV |")
    L.append("|---|---|---:|---:|---:|---:|---:|---:|---:|")
    for w in A.WORLDS:
        base = cases[(w, "base", "mean")]
        ekm = cases[(w, "ensemble_knowledge", "mean")]
        ekmed = cases[(w, "ensemble_knowledge", "median")]
        for label, v, ratio_ci, mm_ci, rmean in [
            ("Ensemble + Knowledge (mean)", ekm, A.boot_ratio_ci(ekm, base), None,
             restr[(w, "ensemble_knowledge", "mean")].mean()),
            ("Ensemble + Knowledge (median)", ekmed, A.boot_ratio_ci(ekmed, base),
             A.boot_ratio_ci(ekmed, ekm), restr[(w, "ensemble_knowledge", "median")].mean()),
        ]:
            m, lo, hi = A.t_interval(v)
            ratio = v.mean() / base.mean()
            rtxt = f"{ratio:.3f} ({ratio_ci[0]:.3f} – {ratio_ci[1]:.3f})"
            mmtxt = "—" if mm_ci is None else (
                f"{ekmed.mean() / ekm.mean():.3f} ({mm_ci[0]:.3f} – {mm_ci[1]:.3f})")
            cv = v.std(ddof=1) / v.mean()
            L.append(f"| {A.WORLD_LABEL[w]} | {label} | {A.fmt(m)} | {A.fmt(lo)} – {A.fmt(hi)} | "
                     f"{A.fmt(v.min())} – {A.fmt(v.max())} | {rtxt} | {mmtxt} | {rmean:.2f} | {cv:.3f} |")
    L.append("")
    L.append("Reaction timing, Ensemble + Knowledge (median) — same definitions as the reaction-timing section:")
    L.append("")
    L.append("| World | First ≥20%: median (Q1–Q3), runs reaching | First ≥50%: median (Q1–Q3), runs reaching | Peak restriction wk | Peak cases wk | Lag (wk) | Reversals |")
    L.append("|---|---|---|---|---|---|---|")
    for w in A.WORLDS:
        s = A.timing_summary(mist_med[(w, "ensemble_knowledge", "median")])
        (m20, n20), (m50, n50) = s["first_20"], s["first_50"]
        pr, pc, lg, rv = s["peak_restr_week"], s["peak_cases_week"], s["lag"], s["reversals"]
        L.append(f"| {A.WORLD_LABEL[w]} | {A.first_cell(m20, n20)} | "
                 f"{A.first_cell(m50, n50)} | "
                 f"{pr[0]:.0f} ({pr[1]:.0f}–{pr[2]:.0f}) | {pc[0]:.0f} ({pc[1]:.0f}–{pc[2]:.0f}) | "
                 f"{lg[0]:.0f} ({lg[1]:.0f}–{lg[2]:.0f}) | {rv[0]:.0f} ({rv[1]:.0f}–{rv[2]:.0f}) |")
    L.append("")

    path = ROOT / "ANALYSIS.md"
    text = path.read_text()
    old = ("Ensemble + Knowledge with median aggregation: no runs in the saved data at the time of "
           "this analysis (median tree contains the Ensemble condition only).")
    assert old in text, "closing paragraph not found — file changed since the EK rows were planned"
    path.write_text(text.replace(old, "\n".join(L)))
    print("EK rows appended. EK median cases means:",
          {w: float(cases[(w, "ensemble_knowledge", "median")].mean()) for w in A.WORLDS})


if __name__ == "__main__":
    main()
