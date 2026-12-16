"""ROR of each GLP-1 drug against weight-loss-drug reports, next to the
ROR against all drugs and against diabetes drugs."""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.disproportionality import disproportionality  # noqa: E402

cfg = snakemake.config  # noqa: F821
inp, out = snakemake.input, snakemake.output  # noqa: F821

m = pd.read_csv(inp.diabetes).merge(pd.read_csv(inp.counts), on="event", suffixes=("_diab", ""))
a, b = m["a"], m["n_drug"] - m["a"]
c, d = m["comp_event"], m["comp_total"] - m["comp_event"]
r = disproportionality(a, b, c, d)
m["ROR_vs_obesity_drugs"], m["ROR_lo_vs_obesity_drugs"], m["ROR_hi_vs_obesity_drugs"] = (
    r["ROR"], r["ROR_lo"], r["ROR_hi"])
m["signal_vs_obesity_drugs"] = (m["a"] >= cfg["min_cases"]) & (m["ROR_lo_vs_obesity_drugs"] > 1)
m["comparator_events"] = m["comp_event"]
# A zero cell gets 0.5 added (Haldane), so the ROR is only a rough guide there.
m["zero_cell_corrected"] = r["haldane_applied"]
cols = ["drug", "event", "event_group", "a", "ROR_all_drugs", "ROR_vs_diabetes_drugs",
        "signal_vs_diabetes_drugs", "comparator_events", "comp_total", "ROR_vs_obesity_drugs",
        "ROR_lo_vs_obesity_drugs", "ROR_hi_vs_obesity_drugs", "signal_vs_obesity_drugs",
        "zero_cell_corrected"]
m[cols].round(3).to_csv(out.table, index=False)
print(m[m.drug.isin(["SEMAGLUTIDE", "TIRZEPATIDE"])][["drug", "event", "comparator_events",
      "ROR_vs_diabetes_drugs", "ROR_vs_obesity_drugs", "ROR_lo_vs_obesity_drugs"]].to_string())
