"""Step 6a: negative-control events (pre-specified in paper/protocol.md).

Eight events that GLP-1 drugs are not thought to cause. If the change-point
and inflation-factor method also finds big surges for these, it is not
specific. Daily counts are summed to quarters; the full-period counts are the
sum of the quarters, so only three API calls are needed per event.
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src import openfda as fda  # noqa: E402

cfg = snakemake.config  # noqa: F821
c = cfg["confirmatory"]
out = snakemake.output  # noqa: F821
window = fda.date_filter(cfg["date_start"], cfg["date_end"])


def daily(search):
    return {r["time"]: r["count"] for r in fda.count(search, "receivedate", limit=None)}


ts = []
for e in c["negative_controls"]:
    for key, val in daily(fda.build_search(window, fda.event_clause(e))).items():
        ts.append(dict(series="n_event", drug="", event=e, date=key, reports=val))
    for d in c["negative_control_drugs"]:
        for key, val in daily(fda.build_search(window, fda.drug_clause(d),
                                               fda.event_clause(e))).items():
            ts.append(dict(series="a", drug=d, event=e, date=key, reports=val))
    print("negative control", e, "done")
t = pd.DataFrame(ts)
t["quarter"] = pd.to_datetime(t["date"], format="%Y%m%d").dt.to_period("Q").astype(str)
q = t.groupby(["series", "drug", "event", "quarter"], as_index=False)["reports"].sum()
q.to_csv(out.timeseries, index=False)

tot = q.groupby(["series", "drug", "event"], as_index=False)["reports"].sum()
targeted = pd.read_csv("data/processed/targeted_counts.csv")
base = targeted[targeted.stratum.eq("all")].drop_duplicates("drug").set_index("drug")
rows = []
for e in c["negative_controls"]:
    n_event = int(tot.query("series=='n_event' and event==@e").reports.sum())
    for d in c["negative_control_drugs"]:
        a = int(tot.query("series=='a' and drug==@d and event==@e").reports.sum())
        rows.append(dict(drug=d, event=e, a=a, n_drug=int(base.loc[d, "n_drug"]),
                         n_event=n_event, N=int(base.loc[d, "N"])))
pd.DataFrame(rows).to_csv(out.totals, index=False)
print(pd.DataFrame(rows).to_string(index=False))
