"""Step 4a: download the individual reports behind the headline signals.

Signal detection works on counts. Signal VALIDATION needs the cases. For each
drug/event pair in config["case_pairs"] this script pages through every
matching report and keeps a compact, de-identified extract (one row per report)
with only the fields needed for case review. The full JSON is not stored.
"""
import re
import sys
import time
from pathlib import Path

import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src import openfda as fda  # noqa: E402

cfg = snakemake.config  # noqa: F821
out = snakemake.output  # noqa: F821
window = fda.date_filter(cfg["date_start"], cfg["date_end"])

AGE_TO_YEARS = {"800": 10, "801": 1, "802": 1 / 12, "803": 1 / 52, "804": 1 / 365, "805": 1 / 8760}
DATE_RE = re.compile(r"CASE EVENT DATE:\s*(\d{4,8})")


def page(search, skip):
    url = f"{fda.BASE_URL}?search={search}&limit=100&skip={skip}"
    for attempt in range(5):
        r = requests.get(url + (f"&api_key={fda.API_KEY}" if fda.API_KEY else ""), timeout=120)
        if r.status_code == 200:
            time.sleep(0.3)
            return r.json()["results"]
        if r.status_code == 404:
            return []
        time.sleep(2 ** attempt)
    r.raise_for_status()


def extract(rep, drug, event):
    p = rep.get("patient", {})
    drugs = p.get("drug", [])
    mine = [d for d in drugs
            if drug in [s.upper() for s in [d.get("activesubstance", {}).get("activesubstancename", "")]]]
    roles = sorted({d.get("drugcharacterization", "") for d in mine})
    starts = sorted(d.get("drugstartdate", "") for d in mine if d.get("drugstartdate"))
    indic = sorted({d.get("drugindication", "").upper() for d in mine if d.get("drugindication")})
    reacs = p.get("reaction", [])
    target = [r for r in reacs if r.get("reactionmeddrapt", "").upper() == event]
    age, unit = p.get("patientonsetage"), p.get("patientonsetageunit")
    try:
        age_y = float(age) * AGE_TO_YEARS.get(unit, float("nan")) if age else None
    except ValueError:
        age_y = None
    m = DATE_RE.search((p.get("summary") or {}).get("narrativeincludeclinical", "") or "")
    subs = sorted({d.get("activesubstance", {}).get("activesubstancename", "").upper()
                   for d in drugs if d.get("activesubstance")})
    return dict(
        drug=drug, event=event,
        safetyreportid=rep.get("safetyreportid"),
        receivedate=rep.get("receivedate"),
        companynumb=rep.get("companynumb"),
        reporttype=rep.get("reporttype"),
        serious=rep.get("serious"),
        death=rep.get("seriousnessdeath"),
        hospitalization=rep.get("seriousnesshospitalization"),
        disabling=rep.get("seriousnessdisabling"),
        lifethreatening=rep.get("seriousnesslifethreatening"),
        qualification=(rep.get("primarysource") or {}).get("qualification"),
        country=rep.get("occurcountry"),
        age_years=age_y,
        sex=p.get("patientsex"),
        drug_roles="|".join(roles),          # 1 suspect, 2 concomitant, 3 interacting
        drug_start=starts[0] if starts else None,
        indications="|".join(indic),
        event_date=m.group(1) if m else None,
        event_outcome=target[0].get("reactionoutcome") if target else None,
        n_drugs=len(drugs),
        n_reactions=len(reacs),
        all_reactions="|".join(sorted({r.get("reactionmeddrapt", "").upper() for r in reacs})),
        all_substances="|".join(subs),
    )


rows = []
for pair in cfg["case_pairs"]:
    drug, event = pair["drug"], pair["event"]
    search = fda.build_search(window, fda.drug_clause(drug), fda.event_clause(event))
    total = fda.total(search)
    for skip in range(0, total, 100):
        for rep in page(search, skip):
            rows.append(extract(rep, drug, event))
    print(f"{drug} + {event}: {total} reports downloaded")

pd.DataFrame(rows).to_csv(out.cases, index=False)
