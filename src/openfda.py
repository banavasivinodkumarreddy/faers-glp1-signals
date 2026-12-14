"""Small, cached client for the openFDA drug adverse event API.

Why a cache? openFDA allows about 1,000 requests per day without an API key.
Every response is saved under data/raw/cache/ keyed by the exact query, so a
re-run of the pipeline costs zero requests and gives identical numbers.

Only report COUNTS are downloaded. No individual report is stored.
"""
from __future__ import annotations

import hashlib
import json
import os
import time
from pathlib import Path
from urllib.parse import quote

import requests

BASE_URL = "https://api.fda.gov/drug/event.json"
CACHE_DIR = Path(os.environ.get("OPENFDA_CACHE", "data/raw/cache"))
API_KEY = os.environ.get("OPENFDA_API_KEY")  # optional, raises the daily limit

# Reports whose primary source is a physician (1), pharmacist (2) or other
# health professional (3). Used for the sensitivity analysis.
HCP_FILTER = "primarysource.qualification:(1+OR+2+OR+3)"


def phrase(term: str) -> str:
    """Quote a multi-word term for an openFDA exact-match search."""
    return '"' + quote(term, safe="").replace("%20", "+") + '"'


def date_filter(start: str, end: str) -> str:
    return f"receivedate:[{start}+TO+{end}]"


def build_search(*clauses: str | None) -> str:
    return "+AND+".join(c for c in clauses if c)


def drug_clause(drug: str) -> str:
    return f"patient.drug.activesubstance.activesubstancename.exact:{phrase(drug)}"


def drugs_clause(drugs: list[str]) -> str:
    """Match a report that mentions ANY of the listed active substances."""
    return ("patient.drug.activesubstance.activesubstancename.exact:("
            + "+".join(phrase(d) for d in drugs) + ")")


def event_clause(event: str) -> str:
    return f"patient.reaction.reactionmeddrapt.exact:{phrase(event)}"


def events_clause(events: list[str]) -> str:
    """Match a report that has ANY of the listed Preferred Terms."""
    return ("patient.reaction.reactionmeddrapt.exact:("
            + "+".join(phrase(e) for e in events) + ")")


def _get(url: str) -> dict:
    """GET a URL with caching and polite retries. Returns parsed JSON."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(url.encode()).hexdigest()
    path = CACHE_DIR / f"{key}.json"
    if path.exists():
        return json.loads(path.read_text())

    full_url = url + (f"&api_key={API_KEY}" if API_KEY else "")
    for attempt in range(5):
        resp = requests.get(full_url, timeout=60)
        if resp.status_code == 404:  # openFDA says "No matches found"
            data = {"meta": {"results": {"total": 0}}, "results": []}
            break
        if resp.status_code in (429, 500, 502, 503):
            time.sleep(2 ** attempt)
            continue
        resp.raise_for_status()
        data = resp.json()
        break
    else:
        raise RuntimeError(f"openFDA kept failing for {url}")

    # Keep the query next to the answer so the cache is human-auditable.
    data["_query_url"] = url
    data["_fetched_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    if "&count=" not in url:
        # A total() query also returns one full example report. We only need
        # the count, so drop the report rather than store patient-level data.
        data["results"] = []
    path.write_text(json.dumps(data))
    time.sleep(0.3)  # stay well under the 240 requests/minute limit
    return data


def total(search: str) -> int:
    """Number of reports matching a search."""
    url = f"{BASE_URL}?search={search}&limit=1"
    data = _get(url)
    return int(data["meta"]["results"]["total"])


def count(search: str, field: str, limit: int | None = 100) -> list[dict]:
    """Top values of `field` among matching reports, as [{'term','count'}].

    Without an API key openFDA refuses limit=1000, so keep limit <= 500.
    For date fields pass limit=None: openFDA then returns the full daily series.
    """
    url = f"{BASE_URL}?search={search}&count={field}" + (f"&limit={limit}" if limit else "")
    return _get(url).get("results", [])


def last_updated() -> str:
    """Date openFDA last refreshed FAERS (not cached on purpose)."""
    resp = requests.get(f"{BASE_URL}?limit=1", timeout=60)
    resp.raise_for_status()
    return resp.json()["meta"]["last_updated"]
