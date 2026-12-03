"""Step 3: figures for the README and the explainer."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm  # noqa: E402

cfg = snakemake.config  # noqa: F821
inp, out = snakemake.input, snakemake.output  # noqa: F821

DRUGS = cfg["drugs"]
# Fixed colour per drug (colour follows the drug in every figure) plus a
# distinct marker shape so the figures still read in greyscale or for
# colour-blind readers.
COLOR = dict(zip(DRUGS, ["#257de0", "#f47230", "#00b894", "#f2a600", "#6a4ce2"]))
MARKER = dict(zip(DRUGS, ["o", "s", "D", "^", "v"]))
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e7e7e7"
plt.rcParams.update({
    "font.size": 9, "axes.edgecolor": "#c2c2c2", "axes.labelcolor": INK,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False,
    "axes.spines.right": False, "figure.dpi": 150, "savefig.bbox": "tight",
})
nice = lambda d: d.capitalize()  # noqa: E731

t = pd.read_csv(inp.targeted)
events = [e for g in cfg["events"].values() for e in g]
groups = cfg["events"]
window = f"{cfg['date_start'][:4]} to {cfg['date_end'][:4]} (received by {cfg['date_end'][:4]}-{cfg['date_end'][4:6]})"

# ---------------------------------------------------------------- figure 1 ---
# Forest plot: ROR with 95% CI, every targeted event, every drug.
allr = t[t.stratum == "all"].set_index(["event", "drug"])
fig, ax = plt.subplots(figsize=(7.5, 0.42 * len(events) * 1.25 + 1.5))
y, yticks, ylabels, sep = 0, [], [], []
step = 0.16
for g, evs in groups.items():
    sep.append((y - 0.6, g))
    for e in evs:
        for i, d in enumerate(DRUGS):
            r = allr.loc[(e, d)]
            yy = y + (i - 2) * step
            ax.plot([r.ROR_lo, r.ROR_hi], [yy, yy], color=COLOR[d], lw=1.5, solid_capstyle="round")
            ax.plot(r.ROR, yy, MARKER[d], color=COLOR[d], ms=4.5, mec="white", mew=0.6,
                    label=nice(d) if (e == events[0]) else None)
        yticks.append(y)
        ylabels.append(e.capitalize())
        y += 1.25
    y += 0.6
ax.axvline(1, color=MUTED, lw=1, ls="--")
ax.set_xscale("log")
ax.set_yticks(yticks, ylabels)
ax.invert_yaxis()
for yy, g in sep:
    ax.text(0.0, yy, g, transform=ax.get_yaxis_transform(), ha="right", va="bottom",
            fontsize=8.5, fontweight="bold", color=INK)
ax.grid(axis="x", color=GRID, lw=0.6)
ax.set_xlabel("Reporting odds ratio (log scale, 95% CI). Right of the dashed line = reported more often than expected")
ax.set_title(f"How often each event is reported with each GLP-1 drug vs all other FAERS reports\n{window}",
             loc="left", fontsize=10, color=INK)
ax.legend(loc="lower right", frameon=False, fontsize=8)
fig.savefig(out.forest)
plt.close(fig)

# ---------------------------------------------------------------- figure 2 ---
# Heatmap of ROR (log2) with the value written in every cell.
m = allr["ROR"].unstack()[DRUGS].loc[events]
sig = allr["signal_ror"].unstack()[DRUGS].loc[events]
a = allr["a"].unstack()[DRUGS].loc[events]
cmap = LinearSegmentedColormap.from_list("div", ["#257de0", "#efefef", "#ec4647"])
vals = np.log2(m.values)
lim = np.nanmax(np.abs(vals))
fig, ax = plt.subplots(figsize=(6.2, 0.36 * len(events) + 1.6))
im = ax.imshow(vals, cmap=cmap, norm=TwoSlopeNorm(0, -lim, lim), aspect="auto")
for i in range(len(events)):
    for j in range(len(DRUGS)):
        txt = f"{m.values[i, j]:.1f}" + ("" if sig.values[i, j] else " ns")
        if a.values[i, j] < 3:
            txt = f"n={int(a.values[i, j])}"
        ax.text(j, i, txt, ha="center", va="center", fontsize=7.5, color=INK)
ax.set_xticks(range(len(DRUGS)), [nice(d) for d in DRUGS], rotation=0)
ax.set_yticks(range(len(events)), [e.capitalize() for e in events])
ax.tick_params(length=0)
for s in ax.spines.values():
    s.set_visible(False)
cb = fig.colorbar(im, ax=ax, shrink=0.6, pad=0.02)
ticks = [-4, -2, -1, 0, 1, 2, 4, 6]
ticks = [k for k in ticks if abs(k) <= lim]
cb.set_ticks(ticks, labels=[f"{2 ** k:g}" for k in ticks])
cb.set_label("ROR (log scale)")
ax.set_title("Reporting odds ratio per drug and event\n'ns' = lower 95% CI not above 1", loc="left",
             fontsize=10, color=INK)
fig.savefig(out.heatmap)
plt.close(fig)

# ---------------------------------------------------------------- figure 3 ---
q = pd.read_csv(inp.quarterly)
q = q[q.quarter <= "2026Q2"]
fig, ax = plt.subplots(figsize=(7.5, 3.6))
xs = sorted(q.quarter.unique())
pos = {k: i for i, k in enumerate(xs)}
ends = []
for d in DRUGS:
    s = q[q.drug == d].sort_values("quarter")
    ax.plot([pos[k] for k in s.quarter], s.reports, color=COLOR[d], lw=2, label=nice(d))
    if len(s):
        ends.append([s.reports.iloc[-1], d, pos[s.quarter.iloc[-1]]])
# Nudge end labels apart so they never overlap.
ends.sort()
gap = q.reports.max() * 0.045
for i in range(1, len(ends)):
    ends[i][0] = max(ends[i][0], ends[i - 1][0] + gap)
for yv, d, xv in ends:
    ax.text(xv + 0.6, yv, nice(d), color=INK, fontsize=8, va="center")
tick_idx = [i for i, k in enumerate(xs) if k.endswith("Q1")]
ax.set_xticks(tick_idx, [xs[i][:4] for i in tick_idx])
ax.grid(axis="y", color=GRID, lw=0.6)
ax.set_ylabel("Reports received per quarter")
ax.set_xlim(0, len(xs) + 7)
ax.legend(frameon=False, fontsize=8, loc="upper left")
ax.set_title("FAERS reports mentioning each GLP-1 drug, by quarter received", loc="left",
             fontsize=10, color=INK)
fig.savefig(out.trend)
plt.close(fig)

# ---------------------------------------------------------------- figure 4 ---
# Sensitivity: does the ROR hold when only health professionals' reports count?
w = t.pivot_table(index=["event", "drug"], columns="stratum", values=["ROR", "a"]).dropna()
fig, axes = plt.subplots(1, len(DRUGS), figsize=(12, 2.9), sharex=True, sharey=True)
for ax, d in zip(axes, DRUGS):
    s = w.xs(d, level="drug")
    s = s[(s[("a", "all")] >= 3) & (s[("a", "hcp")] >= 3)]
    ax.scatter(s[("ROR", "all")], s[("ROR", "hcp")], s=22, color=COLOR[d],
               marker=MARKER[d], edgecolor="white", lw=0.6, zorder=3)
    lo, hi = 0.1, 200
    ax.plot([lo, hi], [lo, hi], color=MUTED, lw=0.8, ls="--")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlim(lo, hi); ax.set_ylim(lo, hi)
    ax.grid(color=GRID, lw=0.5)
    ax.set_title(nice(d), fontsize=9, color=INK)
    ax.set_xlabel("ROR, all reports")
axes[0].set_ylabel("ROR, health-professional\nreports only")
fig.suptitle("Sensitivity check. Points on the dashed line mean the signal does not depend on who reported it",
             x=0.01, y=1.06, ha="left", fontsize=10, color=INK)
fig.savefig(out.sensitivity)
plt.close(fig)

# ---------------------------------------------------------------- figure 5 ---
# Untargeted screen: strongest 10 signals per drug (ranked by lower 95% CI).
sc = pd.read_csv(inp.screen)
sc = sc[sc.signal_ror & sc.signal_evans]
fig, axes = plt.subplots(len(DRUGS), 1, figsize=(7.5, 2.3 * len(DRUGS)))
for ax, d in zip(axes, DRUGS):
    s = sc[sc.drug == d].nlargest(10, "ROR_lo").iloc[::-1]
    ax.set_axisbelow(True)
    ax.barh(range(len(s)), s.ROR_lo, color=COLOR[d], height=0.6)
    ax.set_yticks(range(len(s)), [e.capitalize()[:42] for e in s.event], fontsize=7.5)
    for i, (v, n) in enumerate(zip(s.ROR_lo, s.a)):
        ax.text(v, i, f"  {v:.0f} (n={n:,})", va="center", fontsize=7, color=MUTED)
    ax.set_xscale("log")
    ax.set_xlim(1, s.ROR_lo.max() * 6 if len(s) else 10)
    ax.grid(axis="x", color=GRID, lw=0.5)
    ax.set_title(nice(d), loc="left", fontsize=9, color=INK)
axes[-1].set_xlabel("Lower 95% CI of the ROR (log scale)")
fig.suptitle("Untargeted screen. Strongest disproportionality among each drug's 100 most reported events",
             x=0.01, ha="left", fontsize=10, color=INK)
fig.tight_layout()
fig.savefig(out.screen_fig)
plt.close(fig)
# ---------------------------------------------------------------- figure 6 ---
# Reports per quarter for debated drug/event pairs: publicity leaves a footprint.
et = pd.read_csv(inp.event_trend)
et = et[et.quarter <= "2026Q2"]
xs = pd.period_range("2018Q1", "2026Q2", freq="Q").astype(str).tolist()
pos = {k: i for i, k in enumerate(xs)}
evs = cfg["trend_events"]
fig, axes = plt.subplots(1, len(evs), figsize=(12, 3.2), sharex=True)
for ax, e in zip(axes, evs):
    for d in cfg["trend_drugs"]:
        s = et[(et.drug == d) & (et.event == e)].set_index("quarter")["reports"]
        s = s.reindex(xs, fill_value=0)
        ax.plot(range(len(xs)), s.values, color=COLOR[d], lw=2, label=nice(d))
    ax.set_title(e.capitalize(), fontsize=9, color=INK, loc="left")
    tick = [i for i, k in enumerate(xs) if k.endswith("Q1") and int(k[:4]) % 2 == 0]
    ax.set_xticks(tick, [xs[i][:4] for i in tick])
    ax.grid(axis="y", color=GRID, lw=0.5)
    ax.set_ylim(bottom=0)
axes[0].set_ylabel("Reports received per quarter")
axes[0].legend(frameon=False, fontsize=8, loc="upper left")
fig.suptitle("When were these events reported? Sudden jumps often follow news, studies or lawsuits, not a change in the drug",
             x=0.01, y=1.04, ha="left", fontsize=10, color=INK)
fig.tight_layout()
fig.savefig(out.event_trend)
plt.close(fig)
print("Figures written.")
