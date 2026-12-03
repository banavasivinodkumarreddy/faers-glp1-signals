"""Step 2: turn report counts into PRR / ROR tables with signal flags."""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.disproportionality import score_table  # noqa: E402

cfg = snakemake.config  # noqa: F821
inp, out = snakemake.input, snakemake.output  # noqa: F821

rules = dict(min_cases=cfg["min_cases"], prr_threshold=cfg["prr_threshold"],
             chi2_threshold=cfg["chi2_threshold"])
group_of = {e: g for g, evs in cfg["events"].items() for e in evs}

targeted = score_table(pd.read_csv(inp.targeted), **rules)
targeted.insert(2, "event_group", targeted["event"].map(group_of))
targeted.round(4).to_csv(out.targeted, index=False)

screen = score_table(pd.read_csv(inp.screen), **rules)
screen = screen.sort_values(["drug", "ROR_lo"], ascending=[True, False])
screen.round(4).to_csv(out.screen, index=False)

# A compact, human-readable summary: one row per drug/event, all vs HCP-only.
wide = targeted.pivot_table(index=["event_group", "event", "drug"], columns="stratum",
                            values=["a", "ROR", "ROR_lo", "ROR_hi", "signal_ror"],
                            aggfunc="first")
wide.columns = [f"{v}_{s}" for v, s in wide.columns]
wide = wide.reset_index()
order = {e: i for i, e in enumerate(group_of)}
wide = wide.sort_values(["event", "drug"], key=lambda s: s.map(order) if s.name == "event" else s)
wide.round(2).to_csv(out.summary, index=False)
print(wide.head(20).to_string())
