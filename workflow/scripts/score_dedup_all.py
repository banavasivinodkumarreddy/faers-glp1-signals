"""Case-level deduplicated counts for every targeted drug-event pair,
from the reduced quarterly FAERS files, next to the openFDA counts.

Run after fetch_faers_quarterly.py. Writes
  data/processed/faers_ascii_dedup_counts.csv   (small, committed)
  results/tables/dedup_all_pairs.csv
"""
import json
import sys
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.disproportionality import score_table  # noqa: E402
from src.faers_ascii import deduplicate_cases  # noqa: E402

cfg = yaml.safe_load(open(ROOT / "config" / "config.yaml"))
RAW = ROOT / "data" / "raw" / "faers_ascii"
start, end = cfg["date_start"], cfg["date_end"]

if len(sys.argv) < 2 or sys.argv[1] != "--score-only":
    parts, deleted = [], set()
    last_q = f"{end[:4]}q{(int(end[4:6]) - 1) // 3 + 1}"
    files = [f for f in sorted(RAW.glob("*.csv.gz")) if f.name[:6] <= last_q]
    for f in files:
        parts.append(pd.read_csv(f, dtype={"primaryid": str, "caseid": str,
                                           "caseversion": str, "fda_dt": str}))
        deleted |= set(json.load(open(str(f).replace(".csv.gz", "_deleted.json"))))
    allr = pd.concat(parts, ignore_index=True)
    dd = deduplicate_cases(allr, deleted)
    # Same window as openFDA: the FDA receive date of the kept version.
    dd = dd[(dd.fda_dt >= start) & (dd.fda_dt <= end)]
    events = [e for g in cfg["events"].values() for e in g]
    rows = []
    for role in ("any", "sus"):
        for d in cfg["drugs"]:
            nd = int(dd[f"{role}_{d}"].sum())
            for e in events:
                rows.append(dict(role=role, drug=d, event=e,
                                 a=int((dd[f"{role}_{d}"] & dd[f"evt_{e}"]).sum()),
                                 n_drug=nd, n_event=int(dd[f"evt_{e}"].sum()), N=len(dd)))
    pd.DataFrame(rows).to_csv(ROOT / "data/processed/faers_ascii_dedup_counts.csv", index=False)
    json.dump(dict(reports_read=len(allr), cases_after_dedup=len(dd), deleted_ids=len(deleted),
                   quarters=len(parts)),
              open(ROOT / "data/processed/faers_ascii_dedup_meta.json", "w"), indent=2)

c = score_table(pd.read_csv(ROOT / "data/processed/faers_ascii_dedup_counts.csv"))
w = c.pivot_table(index=["drug", "event"], columns="role", values=["a", "ROR", "ROR_lo", "signal_ror"],
                  aggfunc="first")
w.columns = [f"{v}_{r}" for v, r in w.columns]
o = pd.read_csv(ROOT / "results/tables/targeted_signals.csv")
o = o[o.stratum == "all"].set_index(["drug", "event"])[["a", "ROR", "ROR_lo", "signal_ror"]]
o.columns = [f"{x}_openfda" for x in o.columns]
t = o.join(w).reset_index()
t["same_conclusion_dedup_suspect"] = t.signal_ror_openfda == t.signal_ror_sus.astype(bool)
cols = ["drug", "event", "a_openfda", "ROR_openfda", "a_any", "ROR_any", "a_sus", "ROR_sus",
        "ROR_lo_sus", "signal_ror_openfda", "signal_ror_sus", "same_conclusion_dedup_suspect"]
t[cols].round(2).to_csv(ROOT / "results/tables/dedup_all_pairs.csv", index=False)
print(t[cols].round(2).to_string())
