"""Step 4b: signal validation for the headline pairs.

Produces
  case_review.csv     what the individual reports look like (quality, who,
                      why the drug was used, seriousness, confounding drugs,
                      time to onset)
  intraclass.csv      each GLP-1 drug against the other GLP-1 drugs
  changepoints.csv    the quarter where reporting of each pair jumped, and the
                      ROR a reviewer would have seen just before it
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.validation import (  # noqa: E402
    change_point, deduplicate, intraclass_ror, time_to_onset_days, weibull_tto)

cfg = snakemake.config  # noqa: F821
inp, out = snakemake.input, snakemake.output  # noqa: F821

# Drugs that can cause or mimic each event on their own (expert input, from
# drug labels and the clinical literature). Matched on the start of the
# substance name so salts are included ("SERTRALINE HYDROCHLORIDE").
CONFOUNDERS = {
    "OPTIC ISCHAEMIC NEUROPATHY": ["SILDENAFIL", "TADALAFIL", "VARDENAFIL", "AVANAFIL", "AMIODARONE"],
    "IMPAIRED GASTRIC EMPTYING": ["OXYCODONE", "HYDROCODONE", "MORPHINE", "FENTANYL", "TRAMADOL",
                                  "HYDROMORPHONE", "CODEINE", "METHADONE", "TAPENTADOL",
                                  "BUPRENORPHINE", "OXYMORPHONE", "PRAMLINTIDE"],
    "SUICIDAL IDEATION": ["SERTRALINE", "FLUOXETINE", "ESCITALOPRAM", "CITALOPRAM", "PAROXETINE",
                          "BUPROPION", "VENLAFAXINE", "DESVENLAFAXINE", "DULOXETINE", "MIRTAZAPINE",
                          "TRAZODONE", "VORTIOXETINE", "ARIPIPRAZOLE", "QUETIAPINE", "LAMOTRIGINE",
                          "LITHIUM", "ISOTRETINOIN", "MONTELUKAST", "VARENICLINE", "TOPIRAMATE",
                          "PHENTERMINE", "NALTREXONE"],
}


def has_any(subs, prefixes):
    return any(s.startswith(p) for s in str(subs).split("|") for p in prefixes)


def indication_group(txt):
    t = str(txt).upper()
    if any(k in t for k in ("WEIGHT", "OBES", "OVERWEIGHT", "BODY MASS")):
        return "weight"
    if "DIABET" in t or "GLYC" in t or "BLOOD GLUCOSE" in t:
        return "diabetes"
    return "unknown"


cases = pd.read_csv(inp.cases, dtype={"drug_roles": str, "qualification": str, "sex": str,
                                      "drug_start": str, "event_date": str, "serious": str,
                                      "receivedate": str, "event_outcome": str})
dedup = deduplicate(cases)

rows = []
for (drug, event), g in dedup.groupby(["drug", "event"], sort=False):
    raw_n = int(((cases.drug == drug) & (cases.event == event)).sum())
    suspect = g.drug_roles.fillna("").str.contains("1|3")
    hcp = g.qualification.isin(["1", "2", "3"])
    ind = g.indications.map(indication_group)
    known_ind = ind != "unknown"
    out_known = g.event_outcome.isin(["1", "2", "3", "4", "5"])
    tto = [time_to_onset_days(s, e) for s, e in zip(g.drug_start, g.event_date)]
    w = weibull_tto(tto)
    # Sensitivity: day-0 onsets are often a data artefact (start date copied
    # into event date), so refit without them.
    w0 = weibull_tto([x for x in tto if x is not None and x > 0])
    conf = g.all_substances.map(lambda s: has_any(s, CONFOUNDERS.get(event, [])))
    rows.append(dict(
        drug=drug, event=event, reports=raw_n, after_dedup=len(g),
        duplicates_removed=raw_n - len(g),
        pct_suspect=100 * suspect.mean(),
        n_suspect_dedup=int(suspect.sum()),
        pct_hcp=100 * hcp.mean(),
        pct_serious=100 * (g.serious == "1").mean(),
        pct_disabling=100 * (pd.to_numeric(g.disabling, errors="coerce") == 1).mean(),
        pct_hospitalised=100 * (pd.to_numeric(g.hospitalization, errors="coerce") == 1).mean(),
        pct_death=100 * (pd.to_numeric(g.death, errors="coerce") == 1).mean(),
        pct_weight_use_of_known=100 * (ind[known_ind] == "weight").mean() if known_ind.any() else np.nan,
        pct_indication_known=100 * known_ind.mean(),
        median_age=g.age_years.median(),
        pct_female_of_known=100 * (g.sex[g.sex.isin(["1", "2"])] == "2").mean(),
        pct_not_recovered_of_known=100 * g.event_outcome[out_known].isin(["3", "4", "5"]).mean()
        if out_known.any() else np.nan,
        pct_with_confounder_drug=100 * conf.mean(),
        tto_n=w["n"], tto_median_days=w["median_days"], weibull_shape=w["shape"],
        weibull_shape_lo=w["shape_lo"], weibull_shape_hi=w["shape_hi"], tto_pattern=w["pattern"],
        pct_tto_day0=100 * np.mean([x == 0 for x in tto if x is not None]) if w["n"] else np.nan,
        weibull_shape_no_day0=w0["shape"], weibull_shape_no_day0_lo=w0["shape_lo"],
        weibull_shape_no_day0_hi=w0["shape_hi"], tto_pattern_no_day0=w0["pattern"],
    ))
review = pd.DataFrame(rows)
review.round(2).to_csv(out.review, index=False)
print(review.T.to_string())

# TTO values for the figure
tto_rows = []
for _, r in dedup.iterrows():
    d = time_to_onset_days(r.drug_start, r.event_date)
    if d is not None:
        tto_rows.append(dict(drug=r.drug, event=r.event, days=d))
pd.DataFrame(tto_rows).to_csv(out.tto, index=False)

# ---- within-class comparison ------------------------------------------------------
targeted = pd.read_csv(inp.targeted)
ic = pd.concat([intraclass_ror(targeted, "all").assign(stratum="all"),
                intraclass_ror(targeted, "hcp").assign(stratum="hcp")])
ic.round(4).to_csv(out.intraclass, index=False)

# ---- change points -----------------------------------------------------------------
ts = pd.read_csv(inp.timeseries, keep_default_na=False)
curves = pd.read_csv(inp.curves)
cp_rows = []
for pair in cfg["case_pairs"]:
    d, e = pair["drug"], pair["event"]
    a = ts[(ts.series == "a") & (ts.drug == d) & (ts.event == e)].set_index("quarter")["reports"]
    n = ts[(ts.series == "n_drug") & (ts.drug == d)].set_index("quarter")["reports"]
    q = sorted(set(n.index) | set(a.index))
    q = [x for x in q if x <= "2026Q2"]
    av, nv = a.reindex(q, fill_value=0).values, n.reindex(q, fill_value=0).values
    keep = np.cumsum(nv) > 0
    q, av, nv = list(np.array(q)[keep]), av[keep], nv[keep]
    cp = change_point(av, nv)
    brk = q[cp["index"]] if cp["index"] is not None else None
    c = curves[(curves.drug == d) & (curves.event == e)].set_index("quarter")
    before = q[cp["index"] - 1] if cp["index"] else None
    cp_rows.append(dict(
        drug=d, event=e, change_quarter=brk, llr=cp["llr"],
        share_before_pct=100 * cp["p_before"], share_after_pct=100 * cp["p_after"],
        fold_change=cp["fold"],
        reports_before_change=int(av[:cp["index"]].sum()) if cp["index"] else None,
        cumulative_ROR_before_change=c.loc[before, "ROR"] if before in c.index else np.nan,
        cumulative_ROR_lo_before_change=c.loc[before, "ROR_lo"] if before in c.index else np.nan,
        signal_before_change=bool(c.loc[before, "signal"]) if before in c.index else False,
        cumulative_ROR_end=c["ROR"].iloc[-1], cumulative_ROR_lo_end=c["ROR_lo"].iloc[-1],
    ))
cps = pd.DataFrame(cp_rows)
cps["inflation_factor"] = cps.cumulative_ROR_end / cps.cumulative_ROR_before_change
cps.round(4).to_csv(out.changepoints, index=False)
print(cps.to_string())
