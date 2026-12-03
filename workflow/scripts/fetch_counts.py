"""Step 1: download the report counts needed for every 2x2 table.

For each drug D and event E we need four numbers (see docs/03_statistics.md):
    a      reports mentioning D and E
    n_drug reports mentioning D            (a + b)
    n_evt  reports mentioning E            (a + c)
    N      all reports in the window       (a + b + c + d)

Outputs (CSV):
    targeted counts   for the hand-picked events in config, two strata
                      ("all" reports and "hcp" = health-professional reports)
    screen counts     for each drug's top-N reported events, "all" stratum
    quarterly counts  reports per quarter per drug, for the time-trend figure
    metadata          window, openFDA refresh date, totals
"""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src import openfda as fda  # noqa: E402

cfg = snakemake.config  # noqa: F821  (injected by Snakemake)
out = snakemake.output  # noqa: F821

window = fda.date_filter(cfg["date_start"], cfg["date_end"])
strata = {"all": None, "hcp": fda.HCP_FILTER}
drugs = cfg["drugs"]
events = [e for group in cfg["events"].values() for e in group]

# ---- background totals -----------------------------------------------------
N = {s: fda.total(fda.build_search(window, f)) for s, f in strata.items()}
n_drug = {
    (s, d): fda.total(fda.build_search(window, f, fda.drug_clause(d)))
    for s, f in strata.items() for d in drugs
}
print("Total reports in window:", N)

# ---- targeted events ---------------------------------------------------------
rows = []
for s, f in strata.items():
    for e in events:
        n_evt = fda.total(fda.build_search(window, f, fda.event_clause(e)))
        for d in drugs:
            a = fda.total(fda.build_search(window, f, fda.drug_clause(d), fda.event_clause(e)))
            rows.append(dict(stratum=s, drug=d, event=e, a=a,
                             n_drug=n_drug[(s, d)], n_event=n_evt, N=N[s]))
        print(f"[{s}] {e}: done")
pd.DataFrame(rows).to_csv(out.targeted, index=False)

# ---- untargeted screen (all reports only, to save API calls) ---------------
top = {}
for d in drugs:
    res = fda.count(fda.build_search(window, fda.drug_clause(d)),
                    "patient.reaction.reactionmeddrapt.exact", limit=cfg["screen_top_n"])
    top[d] = {r["term"]: r["count"] for r in res}
all_terms = sorted({t for d in drugs for t in top[d]})
print(f"Screen: {len(all_terms)} distinct events across drugs")
n_evt_all = {t: fda.total(fda.build_search(window, fda.event_clause(t))) for t in all_terms}
screen = [dict(stratum="all", drug=d, event=t, a=c, n_drug=n_drug[("all", d)],
               n_event=n_evt_all[t], N=N["all"])
          for d in drugs for t, c in top[d].items()]
pd.DataFrame(screen).to_csv(out.screen, index=False)

# ---- reports per quarter -----------------------------------------------------
q_rows = []
for d in drugs:
    res = fda.count(fda.build_search(window, fda.drug_clause(d)), "receivedate", limit=None)
    # count=receivedate gives daily counts; roll up to quarters here.
    for r in res:
        q_rows.append(dict(drug=d, date=r["time"], reports=r["count"]))
q = pd.DataFrame(q_rows)
if not q.empty:
    q["quarter"] = pd.to_datetime(q["date"], format="%Y%m%d").dt.to_period("Q").astype(str)
    q = q.groupby(["drug", "quarter"], as_index=False)["reports"].sum()
q.to_csv(out.quarterly, index=False)

# ---- reports per quarter for a few debated drug/event pairs ------------------
# Lets us SEE stimulated reporting: does reporting jump after publicity?
e_rows = []
for d in cfg["trend_drugs"]:
    for e in cfg["trend_events"]:
        res = fda.count(fda.build_search(window, fda.drug_clause(d), fda.event_clause(e)),
                        "receivedate", limit=None)
        for r in res:
            e_rows.append(dict(drug=d, event=e, date=r["time"], reports=r["count"]))
et = pd.DataFrame(e_rows)
et["quarter"] = pd.to_datetime(et["date"], format="%Y%m%d").dt.to_period("Q").astype(str)
et.groupby(["drug", "event", "quarter"], as_index=False)["reports"].sum().to_csv(
    out.event_trend, index=False)

meta = dict(date_start=cfg["date_start"], date_end=cfg["date_end"],
            openfda_last_updated=fda.last_updated(),
            total_reports=N, drug_reports={f"{s}|{d}": v for (s, d), v in n_drug.items()},
            drug_field="patient.drug.activesubstance.activesubstancename",
            event_field="patient.reaction.reactionmeddrapt (MedDRA Preferred Term)")
Path(out.meta).write_text(json.dumps(meta, indent=2))
