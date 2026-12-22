"""Do the headline results still hold when the newest FAERS quarter is added?

Uses every reduced quarterly file present (see fetch_faers_quarterly.py),
deduplicates once, then compares the suspect-only ROR for data received up
to the main analysis end (config date_end) with data up to the newest
quarter. Writes results/tables/update_latest_quarter.csv.

Usage: python workflow/scripts/update_quarter.py 20260930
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
new_end = sys.argv[1]
parts, deleted = [], set()
for f in sorted(RAW.glob("*.csv.gz")):
    parts.append(pd.read_csv(f, dtype={"primaryid": str, "caseid": str,
                                       "caseversion": str, "fda_dt": str}))
    deleted |= set(json.load(open(str(f).replace(".csv.gz", "_deleted.json"))))
dd = deduplicate_cases(pd.concat(parts, ignore_index=True), deleted)
pairs = [(c["drug"], c["event"]) for c in cfg["confirmatory"]["its_pairs"]]
pairs += [("TIRZEPATIDE", "SUICIDAL IDEATION")]
rows = []
for label, end in (("to_" + cfg["date_end"], cfg["date_end"]), ("to_" + new_end, new_end)):
    w = dd[(dd.fda_dt >= cfg["date_start"]) & (dd.fda_dt <= end)]
    for d, e in pairs:
        rows.append(dict(window=label, drug=d, event=e, a=int((w[f"sus_{d}"] & w[f"evt_{e}"]).sum()),
                         n_drug=int(w[f"sus_{d}"].sum()), n_event=int(w[f"evt_{e}"].sum()), N=len(w)))
t = score_table(pd.DataFrame(rows))
out = t.pivot_table(index=["drug", "event"], columns="window", values=["a", "ROR", "ROR_lo", "ROR_hi"])
out.columns = [f"{v}_{w}" for v, w in out.columns]
out = out.reset_index().round(2)
out.to_csv(ROOT / "results" / "tables" / "update_latest_quarter.csv", index=False)
print(out.to_string())
