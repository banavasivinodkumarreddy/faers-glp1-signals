"""Step 5b: does public / scientific attention lead FAERS reporting?
And how does reporting compare with how much the drugs are actually used?

Outputs
  attention_monthly.csv     FAERS pair reports, Wikipedia views, PubMed records
  lead_lag.csv              cross-correlation peak and Granger tests per pair
  exposure_rates.csv        FAERS reports per 100,000 Medicare Part D claims
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src import openfda as fda  # noqa: E402
from src.timeseries import cross_correlation, granger_f  # noqa: E402

cfg = snakemake.config  # noqa: F821
inp, out = snakemake.input, snakemake.output  # noqa: F821
A = cfg["attention"]
window = fda.date_filter(cfg["date_start"], cfg["date_end"])
months = pd.period_range("2019-01", "2026-06", freq="M").strftime("%Y%m").tolist()

wp = pd.read_csv(inp.wikipedia, dtype={"month": str})
pm = pd.read_csv(inp.pubmed, dtype={"month": str})


def monthly_faers(drug, event):
    """Daily counts come from the same cached query used for time to signal."""
    res = fda.count(fda.build_search(window, fda.drug_clause(drug), fda.event_clause(event)),
                    "receivedate", limit=None)
    s = pd.Series({r["time"]: r["count"] for r in res}, dtype=float)
    s.index = s.index.str[:6]
    return s.groupby(level=0).sum().reindex(months, fill_value=0)


rows, ll = [], []
for pair in cfg["case_pairs"]:
    d, e = pair["drug"], pair["event"]
    y = monthly_faers(d, e)
    wiki = wp[wp.article == A["event_to_article"][e]].set_index("month")["views"].reindex(months).fillna(0)
    pub = pm[pm.topic == A["event_to_pubmed"][e]].set_index("month")["records"].reindex(months).fillna(0)
    for m in months:
        rows.append(dict(drug=d, event=e, month=m, faers_reports=y[m],
                         wikipedia_views=wiki[m], pubmed_records=pub[m]))
    for name, x in (("wikipedia", wiki), ("pubmed", pub)):
        cc = pd.DataFrame(cross_correlation(x.values, y.values, 6))
        best = cc.loc[cc.r.abs().idxmax()]
        fwd = granger_f(x.values, y.values, 3)   # attention -> reports
        rev = granger_f(y.values, x.values, 3)   # reports -> attention
        ll.append(dict(drug=d, event=e, attention=name,
                       peak_lag_months=int(best.lag), peak_r=best.r, ci95=best.ci95,
                       r_lag0=float(cc.loc[cc.lag == 0, "r"].iloc[0]),
                       granger_attention_to_reports_p=fwd["p_value"],
                       granger_reports_to_attention_p=rev["p_value"]))
pd.DataFrame(rows).to_csv(out.monthly, index=False)
lead = pd.DataFrame(ll)
lead.round(4).to_csv(out.leadlag, index=False)
print(lead.round(3).to_string())

# ---- exposure-adjusted reporting rates (Medicare Part D) -------------------------
cms = pd.read_csv(inp.cms).groupby(["drug", "year"], as_index=False)["claims"].sum()
q = pd.read_csv(inp.quarterly)
q["year"] = q.quarter.str[:4].astype(int)
rep = q.groupby(["drug", "year"], as_index=False)["reports"].sum()
ts = pd.read_csv(inp.timeseries, keep_default_na=False)
ts = ts[ts.series == "a"].copy()
ts["year"] = ts.quarter.str[:4].astype(int)
pair_rep = ts.groupby(["drug", "event", "year"], as_index=False)["reports"].sum()

ex = cms.merge(rep, on=["drug", "year"], how="left")
ex["reports_per_100k_claims"] = 1e5 * ex.reports / ex.claims
rows = []
for pair in cfg["case_pairs"]:
    d, e = pair["drug"], pair["event"]
    pr = pair_rep[(pair_rep.drug == d) & (pair_rep.event == e)][["year", "reports"]]
    m = cms[cms.drug == d].merge(pr, on="year", how="left").fillna({"reports": 0})
    m["event"] = e
    m["pair_reports_per_million_claims"] = 1e6 * m.reports / m.claims
    rows.append(m)
pair_ex = pd.concat(rows)
ex["event"] = "ALL REPORTS"
ex = pd.concat([ex, pair_ex.rename(columns={})], ignore_index=True)
ex = ex[ex.claims > 1000]  # ignore launch-year stubs
ex.round(3).to_csv(out.exposure, index=False)
print(ex.round(2).to_string())
