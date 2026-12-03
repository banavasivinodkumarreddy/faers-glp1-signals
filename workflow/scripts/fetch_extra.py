"""Step 1b: counts for the two upgrades.

1. Restricted comparator. Reports that mention a DPP-4 or SGLT2 inhibitor
   and NO GLP-1 drug. The GLP-1 drug's reports are compared with these instead
   of with the whole database.
2. Time to signal. Daily report counts for every targeted drug/event pair, so
   the 2x2 table can be rebuilt cumulatively quarter by quarter.
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src import openfda as fda  # noqa: E402

cfg = snakemake.config  # noqa: F821
out = snakemake.output  # noqa: F821

window = fda.date_filter(cfg["date_start"], cfg["date_end"])
drugs = cfg["drugs"]
events = [e for group in cfg["events"].values() for e in group]
comp = fda.drugs_clause(cfg["comparator_drugs"])
no_glp1 = "NOT+" + fda.drugs_clause(drugs)

# ---- 1. restricted comparator ---------------------------------------------
comp_total = fda.total(fda.build_search(window, comp, no_glp1))
rows = [dict(event=e, comp_event=fda.total(fda.build_search(window, comp, no_glp1,
                                                              fda.event_clause(e))),
             comp_total=comp_total) for e in events]
pd.DataFrame(rows).to_csv(out.comparator, index=False)
print("Comparator reports (DPP-4 / SGLT2, no GLP-1):", comp_total)


# ---- 2. daily counts for time to signal -----------------------------------
def daily(search):
    return {r["time"]: r["count"] for r in fda.count(search, "receivedate", limit=None)}


ts = []
for key, val in daily(window).items():
    ts.append(dict(series="N", drug="", event="", date=key, reports=val))
for d in drugs:
    for key, val in daily(fda.build_search(window, fda.drug_clause(d))).items():
        ts.append(dict(series="n_drug", drug=d, event="", date=key, reports=val))
for e in events:
    for key, val in daily(fda.build_search(window, fda.event_clause(e))).items():
        ts.append(dict(series="n_event", drug="", event=e, date=key, reports=val))
    for d in drugs:
        for key, val in daily(fda.build_search(window, fda.drug_clause(d),
                                               fda.event_clause(e))).items():
            ts.append(dict(series="a", drug=d, event=e, date=key, reports=val))
    print(f"time series: {e} done")
t = pd.DataFrame(ts)
t["quarter"] = pd.to_datetime(t["date"], format="%Y%m%d").dt.to_period("Q").astype(str)
t.groupby(["series", "drug", "event", "quarter"], as_index=False)["reports"].sum().to_csv(
    out.timeseries, index=False)
