"""Time to signal by when the event HAPPENED versus when it was first REPORTED.

Uses the deduplicated quarterly FAERS case data (fetch_faers_quarterly.py).
Only cases first received in the study window and with an event date known
to at least the month are used, for every cell of the 2x2 table, so the two
timelines differ only in which date places a case in a quarter. Events
dated before 2015 are put in 2015 Q1. Drug in a suspect role.

If the signal appears much earlier by event date, many reports describe
events that happened long before they were reported, a mark of stimulated
(catch-up) reporting.

Writes results/tables/time_to_signal_event_date.csv and
results/tables/report_lag_headline.csv
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.disproportionality import first_signal_quarter  # noqa: E402
from src.faers_ascii import deduplicate_cases  # noqa: E402

cfg = yaml.safe_load(open(ROOT / "config" / "config.yaml"))
RAW = ROOT / "data" / "raw" / "faers_ascii"
start, end = cfg["date_start"], cfg["date_end"]
last_q = f"{end[:4]}q{(int(end[4:6]) - 1) // 3 + 1}"

pairs = [(c["drug"], c["event"]) for c in cfg["confirmatory"]["its_pairs"]]
ids = ["primaryid", "caseid", "caseversion", "fda_dt", "init_fda_dt", "event_dt"]
flags = sorted({f"sus_{d}" for d, _ in pairs} | {f"evt_{e}" for _, e in pairs})
parts, deleted = [], set()
for f in sorted(RAW.glob("*.csv.gz")):
    if f.name[:6] > last_q:
        continue
    parts.append(pd.read_csv(f, usecols=ids + flags, dtype={**{c: str for c in ids},
                                                            **{c: bool for c in flags}}))
    deleted |= set(json.load(open(str(f).replace(".csv.gz", "_deleted.json"))))
dd = deduplicate_cases(pd.concat(parts, ignore_index=True), deleted)
del parts

dd = dd[(dd.init_fda_dt >= start) & (dd.init_fda_dt <= end)]
ev = dd.event_dt.fillna("").str.strip()
dd = dd[ev.str.len() >= 6].copy()
dd["event_month"] = pd.to_datetime(dd.event_dt.str[:6], format="%Y%m", errors="coerce")
dd["init_month"] = pd.to_datetime(dd.init_fda_dt.str[:6], format="%Y%m", errors="coerce")
dd = dd[dd.event_month.notna() & dd.init_month.notna() & (dd.event_month <= dd.init_month)]
floor = pd.Timestamp(start[:4] + "-01-01")
dd["q_event"] = dd.event_month.clip(lower=floor).dt.to_period("Q").astype(str)
dd["q_report"] = dd.init_month.dt.to_period("Q").astype(str)
dd["lag_months"] = ((dd.init_month.dt.year - dd.event_month.dt.year) * 12
                    + dd.init_month.dt.month - dd.event_month.dt.month)
print("Cases with month-level event date:", len(dd))

quarters = sorted(set(dd.q_event) | set(dd.q_report))
rows, lags = [], []
for d, e in pairs:
    for timeline in ("q_event", "q_report"):
        g = dd.groupby(timeline)
        q = pd.DataFrame(dict(quarter=quarters,
                              a=g.apply(lambda x: (x[f"sus_{d}"] & x[f"evt_{e}"]).sum()).reindex(quarters, fill_value=0).values,
                              n_drug=g[f"sus_{d}"].sum().reindex(quarters, fill_value=0).values,
                              n_event=g[f"evt_{e}"].sum().reindex(quarters, fill_value=0).values,
                              N=g.size().reindex(quarters, fill_value=0).values))
        q = q[q.n_drug.cumsum() > 0]
        c = first_signal_quarter(q, min_cases=cfg["min_cases"])
        hit = c[c.signal]
        off = c.index[~c.signal]
        stable = c.loc[c.index > off[-1]] if len(off) else c
        rows.append(dict(drug=d, event=e, timeline="event date" if timeline == "q_event" else "first report date",
                         cases=int(q.a.sum()),
                         first_signal_quarter=hit.quarter.iloc[0] if len(hit) else None,
                         stable_signal_quarter=stable.quarter.iloc[0] if len(stable) else None))
    cases = dd[dd[f"sus_{d}"] & dd[f"evt_{e}"]]
    lags.append(dict(drug=d, event=e, cases=len(cases),
                     median_lag_months=float(np.median(cases.lag_months)) if len(cases) else None,
                     share_reported_over_12_months_late=round(float((cases.lag_months > 12).mean()), 3) if len(cases) else None))
pd.DataFrame(rows).to_csv(ROOT / "results/tables/time_to_signal_event_date.csv", index=False)
pd.DataFrame(lags).to_csv(ROOT / "results/tables/report_lag_headline.csv", index=False)
print(pd.DataFrame(rows).to_string())
print(pd.DataFrame(lags).to_string())
