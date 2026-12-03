"""Step 2b: diabetes-drug comparator and time to signal."""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.disproportionality import disproportionality, first_signal_quarter  # noqa: E402

cfg = snakemake.config  # noqa: F821
inp, out = snakemake.input, snakemake.output  # noqa: F821
mc = cfg["min_cases"]

# ---- restricted comparator ----------------------------------------------------
t = pd.read_csv(inp.targeted)
t = t[t.stratum == "all"][["drug", "event", "event_group", "a", "n_drug", "ROR", "ROR_lo", "ROR_hi"]]
comp = pd.read_csv(inp.comparator)
m = t.merge(comp, on="event")
a, b = m["a"], m["n_drug"] - m["a"]
c, d = m["comp_event"], m["comp_total"] - m["comp_event"]
r = disproportionality(a, b, c, d)
m = m.rename(columns={"ROR": "ROR_all_drugs", "ROR_lo": "ROR_lo_all_drugs", "ROR_hi": "ROR_hi_all_drugs"})
m["ROR_vs_diabetes_drugs"], m["ROR_lo_vs_diabetes_drugs"], m["ROR_hi_vs_diabetes_drugs"] = (
    r["ROR"], r["ROR_lo"], r["ROR_hi"])
m["signal_vs_diabetes_drugs"] = (m["a"] >= mc) & (m["ROR_lo_vs_diabetes_drugs"] > 1)
m.round(4).to_csv(out.comparator, index=False)

# ---- time to signal -------------------------------------------------------------
ts = pd.read_csv(inp.timeseries, keep_default_na=False)
ts = ts[ts.quarter <= f"{cfg['date_end'][:4]}Q{(int(cfg['date_end'][4:6]) - 1) // 3 + 1}"]
quarters = sorted(ts.quarter.unique())
N = ts[ts.series == "N"].set_index("quarter")["reports"].reindex(quarters, fill_value=0)
rows, curves = [], []
for d in cfg["drugs"]:
    nd = ts[(ts.series == "n_drug") & (ts.drug == d)].set_index("quarter")["reports"]
    for e in [x for g in cfg["events"].values() for x in g]:
        ne = ts[(ts.series == "n_event") & (ts.event == e)].set_index("quarter")["reports"]
        aa = ts[(ts.series == "a") & (ts.drug == d) & (ts.event == e)].set_index("quarter")["reports"]
        q = pd.DataFrame(dict(quarter=quarters,
                              a=aa.reindex(quarters, fill_value=0).values,
                              n_drug=nd.reindex(quarters, fill_value=0).values,
                              n_event=ne.reindex(quarters, fill_value=0).values,
                              N=N.values))
        q = q[q.n_drug.cumsum() > 0]  # start once the drug has any report
        c = first_signal_quarter(q, min_cases=mc)
        c["drug"], c["event"] = d, e
        curves.append(c)
        hit = c[c.signal]
        # "Stable" = first quarter from which the signal never switches off again.
        off = c.index[~c.signal]
        stable = c.loc[c.index > off[-1]] if len(off) else c
        rows.append(dict(drug=d, event=e,
                         first_report_quarter=c.quarter.iloc[0] if len(c) else None,
                         first_signal_quarter=hit.quarter.iloc[0] if len(hit) else None,
                         reports_at_signal=int(hit.a.iloc[0]) if len(hit) else None,
                         stable_signal_quarter=stable.quarter.iloc[0] if len(stable) else None,
                         reports_at_stable_signal=int(stable.a.iloc[0]) if len(stable) else None,
                         signal_at_end=bool(c.signal.iloc[-1]) if len(c) else False))
pd.DataFrame(rows).to_csv(out.tts, index=False)
pd.concat(curves).round(4).to_csv(out.curves, index=False)
print(pd.DataFrame(rows).to_string())
