"""Figures 14 and 15: the pre-specified confirmatory analyses."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

cfg = snakemake.config  # noqa: F821
inp, out = snakemake.input, snakemake.output  # noqa: F821
c = cfg["confirmatory"]
COLOR = dict(zip(cfg["drugs"], ["#257de0", "#f47230", "#00b894", "#f2a600", "#6a4ce2"]))
MARKER = dict(zip(cfg["drugs"], ["o", "s", "D", "^", "v"]))
INK, MUTED, GRID, NEUTRAL = "#1f1f1f", "#6b6b6b", "#e7e7e7", "#9a9a9a"
plt.rcParams.update({
    "font.size": 9, "axes.edgecolor": "#c2c2c2", "axes.labelcolor": INK,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False,
    "axes.spines.right": False, "figure.dpi": 150, "savefig.bbox": "tight",
})
short = {"OPTIC ISCHAEMIC NEUROPATHY": "NAION", "IMPAIRED GASTRIC EMPTYING": "Impaired gastric emptying",
         "SUICIDAL IDEATION": "Suicidal ideation"}
name = lambda e: short.get(e, e.capitalize())  # noqa: E731

# ---------------------------------------------------------------- figure 14 ---
nc = pd.read_csv(inp.negative_controls)
ca = pd.read_csv(inp.canada)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(12.5, 5.2), gridspec_kw=dict(width_ratios=[1, 1]))

# A. negative controls: ROR and inflation factor
nc = nc.sort_values(["event", "drug"])
evs = list(dict.fromkeys(nc.event))
for i, e in enumerate(evs):
    for j, d in enumerate(c["negative_control_drugs"]):
        r = nc[(nc.event == e) & (nc.drug == d)].iloc[0]
        y = i + (j - 0.5) * 0.3
        a1.plot([r.ROR_lo, r.ROR_hi], [y, y], color=COLOR[d], lw=2, solid_capstyle="round")
        a1.plot(r.ROR, y, MARKER[d], color=COLOR[d], ms=6, mec="white", mew=1)
a1.axvline(1, color=NEUTRAL, lw=1, ls="--")
a1.axvline(cfg["prr_threshold"], color=NEUTRAL, lw=0.8, ls=":")
a1.text(cfg["prr_threshold"], len(evs) - 0.4, " 2", color=MUTED, fontsize=7.5)
a1.set_xscale("log")
a1.set_yticks(range(len(evs)), [name(e) for e in evs])
a1.invert_yaxis()
a1.set_xlabel("Reporting odds ratio, full period (log scale)")
a1.set_title("A. Negative-control events. None meets the signal rule\nand none shows a surge (fold 5 or more with inflation 3.9 or more)",
             loc="left", fontsize=9.5, color=INK)
a1.grid(axis="x", color=GRID, lw=0.5)
for d in c["negative_control_drugs"]:
    a1.plot([], [], MARKER[d], color=COLOR[d], label=d.capitalize())
a1.legend(frameon=False, loc="upper left", fontsize=8)

# B. FAERS vs Canada Vigilance
ca = ca.dropna(subset=["ROR"]).reset_index(drop=True)
for i, r in ca.iterrows():
    y = i
    a2.plot([r.FAERS_ROR_lo, r.FAERS_ROR_hi], [y - 0.15, y - 0.15], color=COLOR[r.drug], lw=2)
    a2.plot(r.FAERS_ROR, y - 0.15, MARKER[r.drug], color=COLOR[r.drug], ms=6, mec="white", mew=1)
    a2.plot([r.ROR_lo, r.ROR_hi], [y + 0.15, y + 0.15], color=COLOR[r.drug], lw=2, alpha=0.45)
    a2.plot(r.ROR, y + 0.15, MARKER[r.drug], color="white", mec=COLOR[r.drug], ms=6, mew=1.5)
a2.axvline(1, color=NEUTRAL, lw=1, ls="--")
a2.set_xscale("log")
a2.set_yticks(range(len(ca)), [f"{d.capitalize()} + {name(e)}  ({int(a)} Canadian cases)"
                               for d, e, a in zip(ca.drug, ca.event, ca.a)], fontsize=8)
a2.invert_yaxis()
a2.set_xlabel("Reporting odds ratio (log scale)")
a2.set_title("B. Replication in Canada Vigilance. Filled = FAERS, open = Canada\n(tirzepatide and NAION has no Canadian case and is not shown)",
             loc="left", fontsize=9.5, color=INK)
a2.grid(axis="x", color=GRID, lw=0.5)
a2.plot([], [], "o", color=MUTED, label="FAERS")
a2.plot([], [], "o", color="white", mec=MUTED, mew=1.5, label="Canada Vigilance")
a2.legend(frameon=False, loc="lower right", fontsize=8)
fig.tight_layout()
fig.savefig(out.fig14)
plt.close(fig)

# ---------------------------------------------------------------- figure 15 ---
ts = pd.read_csv(inp.timeseries, keep_default_na=False)
its = pd.read_csv(inp.its).set_index(["drug", "event"])
seg = pd.read_csv(inp.segments)
pairs = c["its_pairs"]
fig, axes = plt.subplots(1, len(pairs), figsize=(14, 3.3))
for ax, p in zip(axes, pairs):
    d, e = p["drug"], p["event"]
    a = ts[(ts.series == "a") & (ts.drug == d) & (ts.event == e)].set_index("quarter").reports
    n = ts[(ts.series == "n_drug") & (ts.drug == d)].set_index("quarter").reports
    q = [x for x in n.index if x <= c["last_complete_quarter"] and n[x] >= c["its_min_drug_reports"]]
    share = 100 * a.reindex(q, fill_value=0) / n.reindex(q)
    x = np.arange(len(q))
    ax.plot(x, share.values, color=COLOR[d], lw=2, marker=MARKER[d], ms=3)
    t0 = q.index(p["interruption"])
    ax.axvline(t0, color=INK, lw=1.2, ls="--")
    for _, s in seg[(seg.drug == d) & (seg.event == e)].iterrows():
        if s.quarter in q:
            ax.axvline(q.index(s.quarter), color=NEUTRAL, lw=1, ls=":")
    r = its.loc[(d, e)]
    txt = ("level change not estimable" if pd.isna(r.level_change_RR) else
           f"level change {r.level_change_RR:.1f}\n(95% CI {r.level_change_lo:.1f} to {r.level_change_hi:.1f})")
    ax.text(0.02, 0.97, txt, transform=ax.transAxes, va="top", fontsize=7.5, color=INK)
    step = max(1, len(q) // 5)
    ax.set_xticks(x[::step], [q[i] for i in range(0, len(q), step)], fontsize=7, rotation=45)
    ax.set_title(f"{d.capitalize()} + {name(e)}\nexternal date {p['interruption']}", loc="left",
                 fontsize=8.5, color=INK)
    ax.grid(axis="y", color=GRID, lw=0.5)
axes[0].set_ylabel("% of the drug's reports")
fig.suptitle("Interrupted time series. Dashed line = pre-specified external date, dotted = change points found by binary segmentation",
             x=0.01, ha="left", y=1.05, fontsize=10, color=INK)
fig.tight_layout()
fig.savefig(out.fig15)
plt.close(fig)
