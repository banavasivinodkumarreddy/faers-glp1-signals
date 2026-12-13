"""Signal VALIDATION tools: what a safety scientist does after a signal appears.

Detection asks "is this pair reported more than expected?". Validation asks
"is there enough in the cases to take it forward?". This module holds the
pieces that do not need the network, so they can be unit tested:

* deduplicate()          drop likely duplicate case reports
* change_point()         find the quarter where reporting of a pair jumped
* weibull_tto()          time-to-onset shape (early vs late hazard)
* intraclass_ror()       one GLP-1 drug against the rest of its own class
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from src.disproportionality import disproportionality


# ----------------------------------------------------------------- duplicates --
def deduplicate(cases: pd.DataFrame) -> pd.DataFrame:
    """Remove likely duplicate reports.

    Two passes, both common in FAERS research:
    1. Same manufacturer case number (companynumb) = same case.
    2. Same fingerprint: age (whole years), sex, country, the full set of
       reactions and the full set of drugs. Only applied when age and sex are
       known, otherwise unrelated sparse reports would be merged.
    The most recently received version is kept. Ties on receive date are
    broken by report id with a stable sort, so the same report is kept on
    every pandas version (an unstable sort picked different ties).
    """
    tiebreak = ["receivedate", "safetyreportid"] if "safetyreportid" in cases else ["receivedate"]
    c = cases.sort_values(tiebreak, ascending=False, kind="mergesort").copy()
    has_cn = c["companynumb"].notna() & (c["companynumb"].astype(str).str.len() > 0)
    c = pd.concat([c[has_cn].drop_duplicates(["drug", "event", "companynumb"]), c[~has_cn]])
    fp_ok = c["age_years"].notna() & c["sex"].notna()
    key = ["drug", "event", "age_r", "sex", "country", "all_reactions", "all_substances"]
    c["age_r"] = c["age_years"].round(0)
    c = pd.concat([c[fp_ok].drop_duplicates(key), c[~fp_ok]]).drop(columns="age_r")
    return c.sort_index()


# --------------------------------------------------------------- change point --
def change_point(a: np.ndarray, n: np.ndarray, min_seg: int = 2) -> dict:
    """Single change point in a reporting proportion a/n over time.

    For every possible split, fit one proportion before and one after, and
    compare with a single proportion for the whole series (binomial
    likelihood ratio). The split with the largest ratio is the change point.
    Returns its index, the proportions either side and the fold change.
    """
    a, n = np.asarray(a, float), np.asarray(n, float)

    def ll(x, m):
        p = x.sum() / m.sum() if m.sum() > 0 else 0.0
        p = min(max(p, 1e-12), 1 - 1e-12)
        return float(np.sum(x * np.log(p) + (m - x) * np.log(1 - p)))

    base = ll(a, n)
    best = dict(index=None, llr=0.0)
    for k in range(min_seg, len(a) - min_seg + 1):
        llr = 2 * (ll(a[:k], n[:k]) + ll(a[k:], n[k:]) - base)
        if llr > best["llr"]:
            best = dict(index=k, llr=llr)
    if best["index"] is None:
        return dict(index=None, llr=0.0, p_before=np.nan, p_after=np.nan, fold=np.nan)
    k = best["index"]
    p1 = a[:k].sum() / max(n[:k].sum(), 1)
    p2 = a[k:].sum() / max(n[k:].sum(), 1)
    return dict(index=k, llr=best["llr"], p_before=p1, p_after=p2,
                fold=p2 / p1 if p1 > 0 else np.inf)


# -------------------------------------------------------------- time to onset --
def parse_partial_date(s) -> pd.Timestamp | None:
    """FAERS dates come as YYYY, YYYYMM or YYYYMMDD. Year-only is too vague
    for time to onset, so it returns None. A missing day is set to the 15th."""
    if s is None or (isinstance(s, float) and np.isnan(s)):
        return None
    s = str(s).split(".")[0]
    if len(s) == 8:
        return pd.to_datetime(s, format="%Y%m%d", errors="coerce")
    if len(s) == 6:
        return pd.to_datetime(s + "15", format="%Y%m%d", errors="coerce")
    return None


def time_to_onset_days(start, event) -> float | None:
    a, b = parse_partial_date(start), parse_partial_date(event)
    if a is None or b is None or pd.isna(a) or pd.isna(b):
        return None
    d = (b - a).days
    return float(d) if d >= 0 else None


def weibull_tto(days, n_boot: int = 500, seed: int = 0) -> dict:
    """Fit a Weibull distribution to time-to-onset (days).

    The SHAPE parameter describes how the hazard changes after starting:
      shape < 1  hazard falls over time  (events cluster early: typical of a
                 drug reaction that shows up soon after exposure)
      shape = 1  constant hazard          (what random background events give)
      shape > 1  hazard rises over time   (late, cumulative or wear-out effects)
    A bootstrap 95% CI decides whether the shape differs from 1.
    """
    x = np.asarray([d for d in days if d is not None and d >= 0], float) + 1.0  # day 0 -> 1
    if len(x) < 10:
        return dict(n=len(x), shape=np.nan, shape_lo=np.nan, shape_hi=np.nan,
                    scale=np.nan, median_days=np.nan, pattern="too few cases")
    shape, _, scale = stats.weibull_min.fit(x, floc=0)
    rng = np.random.default_rng(seed)
    boots = []
    for _ in range(n_boot):
        s = rng.choice(x, size=len(x), replace=True)
        boots.append(stats.weibull_min.fit(s, floc=0)[0])
    lo, hi = np.percentile(boots, [2.5, 97.5])
    pattern = ("early (hazard falls)" if hi < 1 else
               "late (hazard rises)" if lo > 1 else "constant (no clear pattern)")
    return dict(n=len(x), shape=shape, shape_lo=lo, shape_hi=hi, scale=scale,
                median_days=float(np.median(x - 1)), pattern=pattern)


# ------------------------------------------------------------------ intraclass --
def intraclass_ror(targeted: pd.DataFrame, stratum: str = "all") -> pd.DataFrame:
    """ROR of each GLP-1 drug against the OTHER GLP-1 drugs only.

    Everyone in the comparison takes a drug of the same class for similar
    reasons, so disease, class publicity and class labelling largely cancel.
    What is left points to drug-specific differences. Reports naming two
    GLP-1 drugs are counted in both groups (rare; noted as a limitation).
    """
    t = targeted[targeted.stratum == stratum]
    rows = []
    for e, g in t.groupby("event"):
        for _, r in g.iterrows():
            o = g[g.drug != r.drug]
            a, b = r.a, r.n_drug - r.a
            c, d = o.a.sum(), (o.n_drug - o.a).sum()
            res = disproportionality(a, b, c, d)
            rows.append(dict(drug=r.drug, event=e, a=a, a_other_glp1=c,
                             ROR_intraclass=float(res["ROR"]),
                             ROR_lo_intraclass=float(res["ROR_lo"]),
                             ROR_hi_intraclass=float(res["ROR_hi"])))
    out = pd.DataFrame(rows)
    out["drug_specific_signal"] = (out.a >= 3) & (out.ROR_lo_intraclass > 1)
    return out
