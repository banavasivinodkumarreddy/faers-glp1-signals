"""Download each quarterly FAERS ASCII file in the window, reduce it to one
flagged row per report (src/faers_ascii.py) and delete the zip. Reduced
quarters are kept in data/raw/faers_ascii/ (gitignored, about 5 MB each).
Re-running skips quarters already done.

Usage: python workflow/scripts/fetch_faers_quarterly.py 2015q1 2026q2
"""
import json
import sys
import time
from pathlib import Path

import requests
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.faers_ascii import reduce_quarter  # noqa: E402

cfg = yaml.safe_load(open(ROOT / "config" / "config.yaml"))
drugs = cfg["drugs"]
events = sorted({e for g in cfg["events"].values() for e in g}
                | {t for g in cfg["term_groups"].values() for t in g["terms"]})
OUT = ROOT / "data" / "raw" / "faers_ascii"
OUT.mkdir(parents=True, exist_ok=True)


def quarters(start, end):
    y, q = int(start[:4]), int(start[-1])
    while (y, q) <= (int(end[:4]), int(end[-1])):
        yield f"{y}q{q}"
        y, q = (y + 1, 1) if q == 4 else (y, q + 1)


for qq in quarters(*sys.argv[1:3]):
    dest = OUT / f"{qq}.csv.gz"
    if dest.exists():
        continue
    url = f"https://fis.fda.gov/content/Exports/faers_ascii_{qq}.zip"
    zp = OUT / f"{qq}.zip"
    for attempt in range(4):
        try:
            with requests.get(url, stream=True, timeout=300) as r:
                r.raise_for_status()
                with open(zp, "wb") as f:
                    for ch in r.iter_content(1 << 20):
                        f.write(ch)
            break
        except Exception as e:  # noqa: BLE001
            print(qq, "retry", attempt, e)
            time.sleep(10 * (attempt + 1))
    t, deleted = reduce_quarter(zp, drugs, events)
    t.to_csv(dest, index=False, compression="gzip")
    json.dump(sorted(deleted), open(OUT / f"{qq}_deleted.json", "w"))
    zp.unlink()
    print(qq, len(t), "reports,", len(deleted), "deleted ids")
