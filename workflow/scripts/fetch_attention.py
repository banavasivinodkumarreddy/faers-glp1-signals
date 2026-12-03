"""Step 5a: outside data that FAERS itself cannot provide.

1. PUBLIC ATTENTION  English Wikipedia monthly pageviews (Wikimedia REST API).
   A measured proxy for how much the public was reading about a topic.
2. SCIENTIFIC ATTENTION  Number of PubMed records per month on each
   GLP-1 safety topic (NCBI E-utilities, entry date).
3. EXPOSURE  Medicare Part D claims per drug per year (CMS "Part D Spending
   by Drug"). A denominator FAERS lacks, for an older, mostly diabetic
   population. Weight-loss-only products are largely excluded from Part D, so
   this is an exposure INDEX for trends, not a count of all users.
All responses are cached in data/raw/cache_external/ for reproducibility.
"""
import hashlib
import json
import time
from pathlib import Path
from urllib.parse import quote

import pandas as pd
import requests

cfg = snakemake.config  # noqa: F821
out = snakemake.output  # noqa: F821
CACHE = Path("data/raw/cache_external")
CACHE.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "research-script/1.0 (python-requests; academic, non-commercial)"}


def get_json(url, params=None, pause=0.5):
    key = hashlib.sha1((url + json.dumps(params, sort_keys=True)).encode()).hexdigest()
    f = CACHE / f"{key}.json"
    if f.exists():
        return json.loads(f.read_text())
    for attempt in range(10):
        r = requests.get(url, params=params, headers=UA, timeout=60)
        if r.status_code == 200:
            data = r.json()
            f.write_text(json.dumps(data))
            time.sleep(pause)
            return data
        if r.status_code == 404:
            return None
        time.sleep(min(120, 5 * 2 ** attempt))  # 429 / 5xx: back off
    r.raise_for_status()


# ---- 2. PubMed records per month per topic ------------------------------------
months = pd.period_range("2015-01", "2026-06", freq="M")
pm_rows = []
for topic, query in cfg["attention"]["pubmed_queries"].items():
    for m in months:
        start, end = m.start_time.strftime("%Y/%m/%d"), m.end_time.strftime("%Y/%m/%d")
        data = get_json("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi",
                        dict(db="pubmed", term=query, datetype="edat", mindate=start,
                             maxdate=end, retmode="json", rettype="count"), pause=0.35)
        pm_rows.append(dict(topic=topic, month=m.strftime("%Y%m"),
                            records=int(data["esearchresult"]["count"])))
    print("pubmed", topic, "done")
pd.DataFrame(pm_rows).to_csv(out.pubmed, index=False)

# ---- 3. Medicare Part D claims -------------------------------------------------
B = f"https://data.cms.gov/data-api/v1/dataset/{cfg['attention']['cms_partd_dataset']}/data"
cms_rows = []
for drug, generics in cfg["attention"]["cms_generic_names"].items():
    for g in generics:
        for r in get_json(B, {"filter[Gnrc_Name]": g}) or []:
            if r.get("Mftr_Name") != "Overall":
                continue
            for k, v in r.items():
                if k.startswith("Tot_Clms_") and v:
                    cms_rows.append(dict(drug=drug, brand=r["Brnd_Name"], year=int(k[-4:]),
                                         claims=int(float(v))))
cms = pd.DataFrame(cms_rows)
cms.to_csv(out.cms, index=False)
print(cms.groupby(["drug", "year"]).claims.sum().unstack())

# ---- 1. Wikipedia pageviews (monthly, July 2015 onward) ------------------------
wp_rows = []
for article in cfg["attention"]["wikipedia_articles"]:
    url = ("https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/"
           f"all-access/user/{quote(article)}/monthly/2015070100/2026063000")
    data = get_json(url, pause=5.0) or {"items": []}
    for it in data["items"]:
        wp_rows.append(dict(article=article, month=it["timestamp"][:6], views=it["views"]))
    print("wikipedia", article, len(data["items"]), "months")
pd.DataFrame(wp_rows).to_csv(out.wikipedia, index=False)

