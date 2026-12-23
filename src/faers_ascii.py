"""Read the FDA's quarterly FAERS ASCII files and deduplicate them.

openFDA keeps one record per safety report but does not merge different
reports about the same case. The quarterly files carry a CASEID and a
CASEVERSION, so the FDA-recommended deduplication is possible:

1. keep only the latest version of each case (highest caseversion, then
   the latest FDA date and highest primaryid if versions tie);
2. drop cases listed in the quarterly "deleted" files.

To keep the files small, each quarter is reduced to one row per report
with flags: one per GLP-1 drug (any role, and suspect role = PS/SS/I) and
one per event of interest.
"""
import io
import re
import zipfile

import pandas as pd

SUSPECT_ROLES = {"PS", "SS", "I"}


def _member(z: zipfile.ZipFile, table: str) -> str | None:
    """Find e.g. DEMO26Q1.txt whatever the folder or letter case."""
    pat = re.compile(rf"(^|/){table}\d\dq\d(_new)?\.txt$", re.I)
    hits = sorted(n for n in z.namelist() if pat.search(n))
    if not hits:
        raise FileNotFoundError(f"no {table} table in {z.filename}")
    new = [n for n in hits if "_new" in n.lower()]  # 2018 Q1 was reissued as *_new
    return (new or hits)[0]


def _read(z, name, usecols):
    with z.open(name) as f:
        raw = f.read().decode("latin-1")
    return pd.read_csv(io.StringIO(raw), sep="$", usecols=lambda c: c.lower() in usecols,
                       dtype=str, keep_default_na=False, on_bad_lines="skip",
                       quoting=3).rename(columns=str.lower)


def reduce_quarter(zip_path, drugs: list[str], events: list[str]) -> tuple[pd.DataFrame, set]:
    """One row per report: caseid, caseversion, primaryid, fda_dt, init_fda_dt
    (first receipt of the case), event_dt (when the event happened) and flags.
    Returns (table, deleted caseids)."""
    z = zipfile.ZipFile(zip_path)
    demo = _read(z, _member(z, "DEMO"), {"primaryid", "caseid", "caseversion", "fda_dt",
                                          "init_fda_dt", "event_dt"})
    drug = _read(z, _member(z, "DRUG"), {"primaryid", "role_cod", "drugname", "prod_ai"})
    reac = _read(z, _member(z, "REAC"), {"primaryid", "pt"})

    out = demo.drop_duplicates("primaryid").set_index("primaryid")
    txt = (drug.prod_ai.str.upper() + " | " + drug.drugname.str.upper())
    for d in drugs:
        hit = drug[txt.str.contains(d, regex=False)]
        out[f"any_{d}"] = out.index.isin(hit.primaryid)
        out[f"sus_{d}"] = out.index.isin(hit[hit.role_cod.str.upper().isin(SUSPECT_ROLES)].primaryid)
    pt = reac.pt.str.upper().str.strip()
    for e in events:
        out[f"evt_{e}"] = out.index.isin(reac.primaryid[pt == e])

    deleted = set()
    for n in z.namelist():
        if re.search(r"delete.*\.txt$", n, re.I):
            deleted |= {x.strip() for x in z.read(n).decode("latin-1").split() if x.strip()}
    return out.reset_index(), deleted


def deduplicate_cases(reports: pd.DataFrame, deleted: set) -> pd.DataFrame:
    """Keep the latest version of each case and drop deleted cases."""
    r = reports[~reports.caseid.isin(deleted)].copy()
    r["_v"] = pd.to_numeric(r.caseversion, errors="coerce").fillna(0)
    r["_p"] = pd.to_numeric(r.primaryid, errors="coerce").fillna(0)
    r = r.sort_values(["caseid", "_v", "fda_dt", "_p"], kind="mergesort")
    return r.drop_duplicates("caseid", keep="last").drop(columns=["_v", "_p"])
