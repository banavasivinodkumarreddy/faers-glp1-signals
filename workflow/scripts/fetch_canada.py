"""Step 6b: replication in a second database (pre-specified in paper/protocol.md).

Health Canada publishes the whole Canada Vigilance Adverse Reaction Online
Database as a zip of dollar-separated text files. This step downloads it once
(about 360 MB, kept out of Git), reads it straight from the zip and keeps only
the counts needed for the 2x2 tables:

  N          all deduplicated reports
  n_drug     reports with the drug as SUSPECT, any product containing it
  n_event    reports with the event (MedDRA preferred term)
  a          reports with both

Duplicates: the extract's report_links file pairs reports Health Canada has
marked as duplicates. For each pair we keep the lower report id.
"""
import json
import zipfile
from pathlib import Path

import pandas as pd
import requests

cfg = snakemake.config["confirmatory"]  # noqa: F821
out = snakemake.output  # noqa: F821
RAW = Path("data/raw/canada")
RAW.mkdir(parents=True, exist_ok=True)
ZIP = RAW / "extract_extrait.zip"

if not ZIP.exists():
    # canada.ca resets HTTP/2 connections through some proxies; requests uses HTTP/1.1.
    with requests.get(cfg["canada_url"], stream=True, timeout=300,
                      headers={"User-Agent": "Mozilla/5.0 (research script)"}) as r:
        r.raise_for_status()
        with open(ZIP, "wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)

z = zipfile.ZipFile(ZIP)
folder = z.namelist()[0].split("/")[0]


def read(name, cols, names):
    with z.open(f"{folder}/{name}.txt") as f:
        return pd.read_csv(f, sep="$", quotechar='"', header=None, usecols=cols,
                           dtype=str, encoding="utf-8",
                           on_bad_lines="skip", low_memory=False).set_axis(names, axis=1)


reports = read("reports", [0, 1, 3], ["report_id", "report_no", "received"])
links = read("report_links", [1, 2, 4], ["report_id", "link_type", "linked_no"])
dup = links[links.link_type.str.upper().eq("DUPLICATE")].merge(
    reports[["report_id", "report_no"]].rename(columns={"report_id": "other_id",
                                                        "report_no": "linked_no"}),
    on="linked_no")
ids = dup[["report_id", "other_id"]].astype(int)
drop = set(ids.max(axis=1)[ids.max(axis=1) != ids.min(axis=1)])
reports["rid"] = reports.report_id.astype(int)
keep = set(reports.rid) - drop
print(f"Canada Vigilance: {len(reports):,} reports, {len(drop):,} dropped as duplicates")

ingr = read("drug_product_ingredients", [1, 4], ["product_id", "ingredient"])
rd = read("report_drug", [1, 2, 3, 4], ["report_id", "product_id", "drugname", "involvement"])
rd = rd[rd.involvement.str.upper().eq("SUSPECT")]
rd["rid"] = rd.report_id.astype(int)
rd = rd[rd.rid.isin(keep)]

react = read("reactions", [1, 5], ["report_id", "pt"])
react["rid"] = react.report_id.astype(int)
react = react[react.rid.isin(keep)]
react["pt"] = react.pt.str.upper().str.strip()

N = len(keep)
rows = []
for drug in cfg["canada_drugs"]:
    prods = set(ingr.loc[ingr.ingredient.str.upper().str.contains(drug, na=False), "product_id"])
    # Product ingredient table OR the reported drug name (ingredient or brand),
    # because some reports name a product the ingredient table does not list.
    names = "|".join([drug] + cfg["canada_brands"][drug])
    hit = rd.product_id.isin(prods) | rd.drugname.str.upper().str.contains(names, na=False)
    drug_ids = set(rd.loc[hit, "rid"])
    for event in cfg["canada_events"]:
        ev_ids = set(react.loc[react.pt.eq(event), "rid"])
        rows.append(dict(database="Canada Vigilance", drug=drug, event=event,
                         a=len(drug_ids & ev_ids), n_drug=len(drug_ids),
                         n_event=len(ev_ids), N=N))
counts = pd.DataFrame(rows)
counts.to_csv(out.counts, index=False)
print(counts.to_string(index=False))
dates = pd.to_datetime(reports.received, format="%d-%b-%y", errors="coerce")
dates = dates.where(dates <= pd.Timestamp.now(), dates - pd.DateOffset(years=100))  # 2-digit years
Path(out.meta).write_text(json.dumps(dict(
    extract_folder=folder, reports_total=len(reports), reports_after_dedup=N,
    duplicates_dropped=len(drop), latest_received=str(dates.max().date()),
    source=cfg["canada_url"]), indent=2))
