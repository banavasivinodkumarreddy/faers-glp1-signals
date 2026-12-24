"""Figure 16: how late reports arrive after the event, for the headline pairs."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

cfg = snakemake.config  # noqa: F821
inp, out = snakemake.input, snakemake.output  # noqa: F821
COLOR = dict(zip(cfg["drugs"], ["#257de0", "#f47230", "#00b894", "#f2a600", "#6a4ce2"]))
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e7e7e7"
plt.rcParams.update({
    "font.size": 9, "axes.edgecolor": "#c2c2c2", "axes.labelcolor": INK,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False,
    "axes.spines.right": False, "figure.dpi": 150, "savefig.bbox": "tight",
})
short = {"OPTIC ISCHAEMIC NEUROPATHY": "NAION", "IMPAIRED GASTRIC EMPTYING": "Impaired gastric emptying",
         "SUICIDAL IDEATION": "Suicidal ideation"}

t = pd.read_csv(inp.lag).sort_values("share_reported_over_12_months_late")
labels = [f"{d.capitalize()} + {short.get(e, e.capitalize())}" for d, e in zip(t.drug, t.event)]
fig, ax = plt.subplots(figsize=(8.5, 3.6))
y = range(len(t))
ax.barh(y, t.share_reported_over_12_months_late * 100, height=0.6,
        color=[COLOR[d] for d in t.drug], edgecolor="white", linewidth=2)
for i, r in enumerate(t.itertuples()):
    ax.text(r.share_reported_over_12_months_late * 100 + 1.5, i,
            f"{r.share_reported_over_12_months_late:.0%}   median {r.median_lag_months:.0f} months, "
            f"{r.cases:,} cases", va="center", color=INK, fontsize=8.5)
ax.set_yticks(list(y), labels)
ax.set_xlim(0, 135)
ax.set_xticks([0, 25, 50, 75, 100])
ax.set_xlabel("Cases first reported more than 12 months after the event (%)")
ax.xaxis.grid(True, color=GRID)
ax.set_axisbelow(True)
ax.legend(handles=[Patch(color=COLOR[d], label=d.capitalize()) for d in ["SEMAGLUTIDE", "TIRZEPATIDE"]],
          frameon=False, loc="lower right")
ax.set_title("Most gastric emptying reports describe events from years earlier (catch-up reporting)",
             loc="left", color=INK, fontsize=10)
fig.text(0, -0.04, "Deduplicated FAERS cases, drug as suspect, first reported 2015 to mid-2026, "
         "with a month-level event date.", color=MUTED, fontsize=7.5)
fig.savefig(out.fig)
