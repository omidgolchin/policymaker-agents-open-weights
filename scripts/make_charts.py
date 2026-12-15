"""Charts for the README.

Main chart: cumulative cases indexed to each model's own Base (= 1.0), by
setup, one panel per world, percentile-bootstrap 95% intervals over the 10
runs (B=10,000, seed 42 — the analysis method). Released GPT-5 nano runs
(seed 42, cut to 365 days) plotted as reference markers.

Second chart: cumulative cases against mean restriction, one point per
model x condition (mean-aggregation setups for all models, median setups
for Mistral), one panel per world.

The script asserts the GPT-5 nano ratios and mean restrictions reproduce
GPT5_NANO_REFERENCE.md before drawing anything.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis as A  # noqa: E402  (loaders + bootstrap, same RNG discipline)

ROOT = A.ROOT
RW = A.RW
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)

SETUPS = [
    ("base_knowledge", "mean", "Knowledge"),
    ("ensemble", "mean", "Ensemble\n(mean)"),
    ("ensemble", "median", "Ensemble\n(median)"),
    ("ensemble_knowledge", "mean", "Ens.+Know.\n(mean)"),
    ("ensemble_knowledge", "median", "Ens.+Know.\n(median)"),
]


def gpt_tree():
    """Released seed-42 runs as {(world, cond, 'mean'): [run dicts]}, days <= 365."""
    root = ROOT / "upstream" / "authors-repo" / "results" / "seed_42"
    out = {}
    for w in A.WORLDS:
        for c in ["base", "base_knowledge", "ensemble", "ensemble_knowledge"]:
            runs = []
            for i in range(1, 11):
                det = pd.read_csv(root / f"{w}_{c}_{i}" / "detailed_steps.csv")
                det = det[det["day"] <= 365].copy()
                runs.append({"dir": f"{w}_{c}_{i}", "steps": det, "det": det})
            out[(w, c, "mean")] = runs
    return out


def cases_of(runs):
    return np.array([A.cum_cases(r) for r in runs])


def restr_of(runs):
    return np.array([A.mean_restriction(r) for r in runs])


def main():
    qwen = A.load_tree(RW / "qwen3-8b")
    mist = A.load_tree(RW / "mistral-7b")
    mist_med = A.load_tree(RW / "mistral-7b-median")
    gpt = gpt_tree()
    trees = {"Qwen3-8B": (qwen, mist), "Mistral-7B": (mist, mist_med),
             "GPT-5 nano (released)": (gpt, None)}
    # for Qwen the "median" tree slot is unused; median setups come from mist_med for Mistral only

    # ---- sanity: GPT-5 nano must reproduce GPT5_NANO_REFERENCE.md
    expect_ratio = {("world1", "base_knowledge"): 0.852, ("world1", "ensemble"): 1.029,
                    ("world1", "ensemble_knowledge"): 0.771, ("world2", "base_knowledge"): 0.838,
                    ("world2", "ensemble"): 0.995, ("world2", "ensemble_knowledge"): 0.834}
    expect_restr = {("world1", "base"): 14.52, ("world1", "base_knowledge"): 26.54,
                    ("world1", "ensemble"): 11.60, ("world1", "ensemble_knowledge"): 29.83,
                    ("world2", "base"): 5.63, ("world2", "base_knowledge"): 14.60,
                    ("world2", "ensemble"): 6.07, ("world2", "ensemble_knowledge"): 14.95}
    for (w, c), exp in expect_ratio.items():
        got = cases_of(gpt[(w, c, "mean")]).mean() / cases_of(gpt[(w, "base", "mean")]).mean()
        assert abs(got - exp) < 0.002, (w, c, got, exp)
    for (w, c), exp in expect_restr.items():
        got = restr_of(gpt[(w, c, "mean")]).mean()
        assert abs(got - exp) < 0.05, (w, c, got, exp)
    print("GPT-5 nano sanity: OK")

    def ratio_point(tree_mean, tree_med, w, cond, agg):
        tree = tree_med if agg == "median" else tree_mean
        if tree is None or (w, cond, agg) not in tree:
            return None
        num = cases_of(tree[(w, cond, agg)])
        base = cases_of(tree_mean[(w, "base", "mean")])
        lo, hi = A.boot_ratio_ci(num, base)
        return num.mean() / base.mean(), lo, hi

    # ---------------- main chart
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6), sharey=True)
    styles = {"Qwen3-8B": dict(marker="o", color="#1f77b4", ls="-"),
              "Mistral-7B": dict(marker="s", color="#d62728", ls="-"),
              "GPT-5 nano (released)": dict(marker="^", color="#555555", ls="--")}
    offsets = {"Qwen3-8B": -0.22, "Mistral-7B": 0.0, "GPT-5 nano (released)": 0.22}
    for ax, w in zip(axes, A.WORLDS):
        ax.axhline(1.0, color="#999999", lw=1)
        for model, (tm, td) in trees.items():
            xs, ys, errs = [], [], [[], []]
            for xi, (cond, agg, _label) in enumerate(SETUPS):
                p = ratio_point(tm, td, w, cond, agg)
                if p is None:
                    continue
                xs.append(xi + offsets[model])
                ys.append(p[0])
                errs[0].append(p[0] - p[1])
                errs[1].append(p[2] - p[0])
            st = styles[model]
            ax.errorbar(xs, ys, yerr=errs, fmt=st["marker"], color=st["color"],
                        ecolor=st["color"], elinewidth=1.2, capsize=3, ms=6,
                        label=model)
            ax.plot(xs, ys, color=st["color"], ls=st["ls"], lw=1, alpha=0.6)
        ax.set_xticks(range(len(SETUPS)))
        ax.set_xticklabels([s[2] for s in SETUPS], fontsize=7.5)
        ax.set_title(A.WORLD_LABEL[w])
        ax.set_xlim(-0.6, len(SETUPS) - 0.4)
        ax.grid(axis="y", alpha=0.3)
    axes[0].set_ylabel("Cumulative cases, indexed to the model's own Base (= 1.0)")
    axes[0].legend(loc="upper left", fontsize=9)
    fig.suptitle("Cumulative cases by setup — each model against its own Base", fontsize=12)
    fig.text(0.5, 0.005, "Median arms are Mistral only. GPT-5 nano markers: released runs, cut to 365 days — not from our pipeline.",
             ha="center", fontsize=9, color="#444444")
    fig.tight_layout(rect=(0, 0.05, 1, 0.94))
    fig.savefig(FIG / "main_chart.png", dpi=200)
    fig.savefig(FIG / "main_chart.svg")
    plt.close(fig)
    print("main_chart.png/.svg written")

    # ---------------- second chart: cases vs mean restriction
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.2), sharex=True)
    conds = [("base", "mean", "Base"), ("base_knowledge", "mean", "Knowledge"),
             ("ensemble", "mean", "Ensemble (mean)"), ("ensemble", "median", "Ensemble (median)"),
             ("ensemble_knowledge", "mean", "Ensemble+Knowledge (mean)"),
             ("ensemble_knowledge", "median", "Ensemble+Knowledge (median)")]
    markers = {"Qwen3-8B": "o", "Mistral-7B": "s", "GPT-5 nano (released)": "^"}
    colors = {"Base": "#333333", "Knowledge": "#2ca02c", "Ensemble (mean)": "#1f77b4",
              "Ensemble (median)": "#17becf", "Ensemble+Knowledge (mean)": "#9467bd",
              "Ensemble+Knowledge (median)": "#e377c2"}
    for ax, w in zip(axes, A.WORLDS):
        for model, (tm, td) in trees.items():
            for cond, agg, label in conds:
                tree = td if agg == "median" else tm
                if tree is None or (w, cond, agg) not in tree:
                    continue
                runs = tree[(w, cond, agg)]
                ax.scatter(restr_of(runs).mean(), cases_of(runs).mean(),
                           marker=markers[model], s=70, color=colors[label],
                           edgecolor="white", linewidth=0.6,
                           label=label if model == "Qwen3-8B" else None)
        ax.set_title(A.WORLD_LABEL[w])
        ax.set_xlabel("Mean restriction (%)")
        ax.grid(alpha=0.3)
    axes[0].set_ylabel("Cumulative cases (mean of 10 runs)")
    from matplotlib.lines import Line2D
    handles = [Line2D([0], [0], marker="o", color="none", markerfacecolor=colors[l],
                      markeredgecolor="white", markersize=8, label=l)
               for _c, _a, l in conds]
    labels = [l for _c, _a, l in conds]
    fig.legend(handles, labels, loc="lower center", ncol=3, fontsize=9,
               bbox_to_anchor=(0.5, 0.005))
    fig.suptitle("Cumulative cases against mean restriction — marker shape = model "
                 "(circle Qwen3-8B, square Mistral-7B, triangle GPT-5 nano released)",
                 fontsize=11)
    fig.subplots_adjust(bottom=0.24, top=0.88)
    fig.savefig(FIG / "cases_vs_restriction.png", dpi=200)
    fig.savefig(FIG / "cases_vs_restriction.svg")
    plt.close(fig)
    print("cases_vs_restriction.png/.svg written")


if __name__ == "__main__":
    main()
