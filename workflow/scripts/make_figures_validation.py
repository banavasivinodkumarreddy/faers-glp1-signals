"""Figures 9 to 13: signal validation, attention and exposure, evidence scorecard."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

cfg = snakemake.config  # noqa: F821
inp, out = snakemake.input, snakemake.output  # noqa: F821
DRUGS = cfg["drugs"]
COLOR = dict(zip(DRUGS, ["#257de0", "#f47230", "#00b894", "#f2a600", "#6a4ce2"]))
MARKER = dict(zip(DRUGS, ["o", "s", "D", "^", "v"]))
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e7e7e7"
plt.rcParams.update({
    "font.size": 9, "axes.edgecolor": "#c2c2c2", "axes.labelcolor": INK,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False,
    "axes.spines.right": False, "figure.dpi": 150, "savefig.bbox": "tight",
})
pairs = [(p["drug"], p["event"]) for p in cfg["case_pairs"]]
short = {"OPTIC ISCHAEMIC NEUROPATHY": "NAION", "IMPAIRED GASTRIC EMPTYING": "Impaired gastric emptying",
         "SUICIDAL IDEATION": "Suicidal ideation"}
label = lambda d, e: f"{d.capitalize()} + {short.get(e, e.capitalize())}"  # noqa: E731

# ---------------------------------------------------------------- figure 9 ---
tto = pd.read_csv(inp.tto)
rev = pd.read_csv(inp.review).set_index(["drug", "event"])
fig, axes = plt.subplots(1, len(pairs), figsize=(13, 2.9), sharey=False)
for ax, (d, e) in zip(axes, pairs):
    x = tto[(tto.drug == d) & (tto.event == e)].days.values
    r = rev.loc[(d, e)]
    if len(x):
        bins = np.logspace(0, np.log10(max(x.max(), 10) + 1), 25)
        ax.hist(x + 1, bins=bins, color=COLOR[d], alpha=0.85, edgecolor="white", linewidth=0.6)
        if np.isfinite(r.weibull_shape):
            g = np.logspace(0, np.log10(bins[-1]), 200)
            pdf = stats.weibull_min.pdf(g, r.weibull_shape, scale=r.weibull_scale) if "weibull_scale" in r else None
    ax.set_xscale("log")
    ax.set_title(f"{label(d, e)}\nn={int(r.tto_n)}, median {r.tto_median_days:.0f} days\n"
                 f"shape {r.weibull_shape:.2f} ({r.weibull_shape_lo:.2f} to {r.weibull_shape_hi:.2f}); "
                 f"without day 0: {r.weibull_shape_no_day0:.2f}",
                 fontsize=7.5, color=INK, loc="left")
    ax.set_xlabel("Days from first dose to event (+1)")
    ax.grid(axis="y", color=GRID, lw=0.5)
axes[0].set_ylabel("Cases")
fig.suptitle("Time to onset. A Weibull shape below 1 means events cluster soon after starting. The bar at 1 is same-day onset, often a data artefact",
             x=0.01, ha="left", y=1.04, fontsize=10, color=INK)
fig.tight_layout()
fig.savefig(out.tto_fig)
plt.close(fig)

# --------------------------------------------------------------- figure 10 ---
ic = pd.read_csv(inp.intraclass)
evs = ["OPTIC ISCHAEMIC NEUROPATHY", "IMPAIRED GASTRIC EMPTYING", "ILEUS", "ASPIRATION",
       "SUICIDAL IDEATION", "PANCREATITIS", "THYROID CANCER", "ALOPECIA"]
fig, ax = plt.subplots(figsize=(7.5, 0.55 * len(evs) + 1.4))
for i, e in enumerate(evs):
    for j, d in enumerate(DRUGS):
        yy = i + (j - 2) * 0.15
        for strat, filled in (("all", True), ("hcp", False)):
            r = ic[(ic.drug == d) & (ic.event == e) & (ic.stratum == strat)]
            if not len(r):
                continue
            r = r.iloc[0]
            off = 0 if filled else 0.06
            lo, hi = max(r.ROR_lo_intraclass, 0.01), r.ROR_hi_intraclass
            ax.plot([lo, hi], [yy + off] * 2, color=COLOR[d], lw=1.2 if filled else 0.8,
                    alpha=1 if filled else 0.6)
            ax.plot(max(r.ROR_intraclass, 0.01), yy + off, MARKER[d], ms=4.5,
                    mfc=COLOR[d] if filled else "white", mec=COLOR[d], mew=1,
                    label=d.capitalize() if (i == 0 and filled) else None)
ax.axvline(1, color=MUTED, ls="--", lw=1)
ax.set_xscale("log")
ax.set_yticks(range(len(evs)), [e.capitalize() for e in evs])
ax.invert_yaxis()
ax.grid(axis="x", color=GRID, lw=0.5)
ax.set_xlabel("ROR against the other four GLP-1 drugs (log scale). Filled = all reports, hollow = clinicians only")
ax.legend(frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(1.01, 1))
ax.set_title("Within-class comparison. Is the signal specific to one drug, or shared by the class?",
             loc="left", fontsize=10, color=INK)
fig.savefig(out.intraclass_fig)
plt.close(fig)

# --------------------------------------------------------------- figure 11 ---
am = pd.read_csv(inp.monthly, dtype={"month": str})
cps = pd.read_csv(inp.changepoints).set_index(["drug", "event"])
fig, axes = plt.subplots(len(pairs), 1, figsize=(8, 1.9 * len(pairs)), sharex=True)
series = [("faers_reports", "FAERS reports", "#257de0"),
          ("wikipedia_views", "Wikipedia views of the condition", "#f47230"),
          ("pubmed_records", "PubMed papers on GLP-1 and the condition", "#00b894")]
for ax, (d, e) in zip(axes, pairs):
    s = am[(am.drug == d) & (am.event == e)].sort_values("month")
    x = pd.PeriodIndex(s.month, freq="M").to_timestamp()
    for col, name, colr in series:
        v = s[col].rolling(3, min_periods=1).mean()
        ax.plot(x, v / v.max() if v.max() > 0 else v, color=colr, lw=1.8, label=name)
    cq = cps.loc[(d, e), "change_quarter"]
    if isinstance(cq, str):
        ax.axvline(pd.Period(cq, freq="Q").start_time, color=MUTED, ls="--", lw=1)
        ax.text(pd.Period(cq, freq="Q").start_time, 1.02, " reporting surge", fontsize=7, color=MUTED,
                va="bottom")
    ax.set_title(label(d, e), loc="left", fontsize=8.5, color=INK)
    ax.set_ylim(0, 1.15)
    ax.set_yticks([0, 0.5, 1])
    ax.grid(axis="y", color=GRID, lw=0.5)
axes[0].legend(frameon=False, fontsize=7.5, ncol=3, loc="lower left", bbox_to_anchor=(0, 1.18))
fig.supylabel("Share of own peak (3-month average)", fontsize=8.5, color=INK)
fig.suptitle("Attention and reporting on one scale. Each line is divided by its own maximum",
             x=0.01, ha="left", y=1.02, fontsize=10, color=INK)
fig.tight_layout()
fig.savefig(out.attention_fig)
plt.close(fig)

# --------------------------------------------------------------- figure 12 ---
ex = pd.read_csv(inp.exposure)
fig, axes = plt.subplots(1, 2, figsize=(11, 3.4))
allr = ex[ex.event == "ALL REPORTS"]
for d in DRUGS:
    s = allr[allr.drug == d].sort_values("year")
    if len(s):
        axes[0].plot(s.year, s.reports_per_100k_claims, marker=MARKER[d], color=COLOR[d], lw=2,
                     ms=5, label=d.capitalize())
axes[0].set_yscale("log")
axes[0].set_title("All FAERS reports per 100,000 Medicare Part D claims", loc="left", fontsize=9, color=INK)
axes[0].legend(frameon=False, fontsize=7.5)
pr = ex[ex.event != "ALL REPORTS"]
for (d, e), s in pr.groupby(["drug", "event"], sort=False):
    s = s.sort_values("year")
    ls = {"OPTIC ISCHAEMIC NEUROPATHY": "-", "IMPAIRED GASTRIC EMPTYING": "--", "SUICIDAL IDEATION": ":"}[e]
    axes[1].plot(s.year, s.pair_reports_per_million_claims, ls=ls, marker=MARKER[d], color=COLOR[d],
                 lw=1.8, ms=4.5, label=label(d, e))
axes[1].set_yscale("symlog", linthresh=1)
axes[1].set_title("Reports of each headline event per million Part D claims", loc="left", fontsize=9, color=INK)
axes[1].legend(frameon=False, fontsize=7, loc="upper left", bbox_to_anchor=(1.01, 1))
for ax in axes:
    ax.grid(axis="y", color=GRID, lw=0.5)
    ax.set_xticks(sorted(ex.year.unique()))
fig.suptitle("Adding a denominator. If reports rose only because use rose, these lines would be flat",
             x=0.01, ha="left", y=1.03, fontsize=10, color=INK)
fig.tight_layout()
fig.savefig(out.exposure_fig)
plt.close(fig)

# --------------------------------------------------------------- figure 13 ---
sc = pd.read_csv(inp.scorecard)
crit = list(dict.fromkeys(sc.criterion))
sym = {"supports": ("✓", "#0aac23"), "mixed": ("~", "#fbb315"), "against": ("✗", "#dc3c3d")}
fig, ax = plt.subplots(figsize=(11, 0.55 * len(pairs) + 2.4))
for i, (d, e) in enumerate(pairs):
    for j, c in enumerate(crit):
        r = sc[(sc.drug == d) & (sc.event == e) & (sc.criterion == c)]
        if not len(r):
            continue
        v = r.verdict.iloc[0]
        ch, colr = sym[v]
        ax.add_patch(plt.Rectangle((j - 0.45, i - 0.4), 0.9, 0.8, color=colr, alpha=0.18, lw=0))
        ax.text(j, i - 0.05, ch, ha="center", va="center", fontsize=13, color=colr, fontweight="bold")
        ax.text(j, i + 0.28, v, ha="center", va="center", fontsize=6.5, color=INK)
ax.set_xlim(-0.5, len(crit) - 0.5)
ax.set_ylim(len(pairs) - 0.5, -0.5)
ax.set_xticks(range(len(crit)), [c.replace(" ", "\n", 2) for c in crit], fontsize=7.5)
ax.xaxis.tick_top()
ax.set_yticks(range(len(pairs)), [label(d, e) for d, e in pairs])
ax.tick_params(length=0)
for s in ax.spines.values():
    s.set_visible(False)
ax.set_title("Evidence scorecard. Each column is one line of evidence; details in results/tables/evidence_scorecard.csv",
             loc="left", fontsize=10, color=INK, pad=48)
fig.savefig(out.scorecard_fig)
plt.close(fig)
print("Validation figures written.")
