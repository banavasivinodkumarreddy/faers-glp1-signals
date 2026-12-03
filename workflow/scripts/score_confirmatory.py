"""Step 6c: the four confirmatory analyses pre-specified in paper/protocol.md.

1. Negative-control events: same change-point and inflation-factor method.
2. Interrupted time series at pre-specified external dates, and multiple
   change points by binary segmentation.
3. Deduplicated, suspect-only numerator for the headline pairs.
4. Replication in Canada Vigilance.
Each analysis ends with the decision rule written in the protocol.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.confirmatory import binary_segmentation, segmented_its  # noqa: E402
from src.disproportionality import (  # noqa: E402
    disproportionality, first_signal_quarter, score_table, two_by_two)
from src.validation import change_point, deduplicate  # noqa: E402

cfg = snakemake.config  # noqa: F821
c = cfg["confirmatory"]
inp, out = snakemake.input, snakemake.output  # noqa: F821
LAST = c["last_complete_quarter"]

ts = pd.read_csv(inp.timeseries, keep_default_na=False)
nc_ts = pd.read_csv(inp.nc_timeseries, keep_default_na=False)
N_q = ts[ts.series == "N"].set_index("quarter")["reports"]


def series(frame, kind, drug="", event=""):
    m = (frame.series == kind) & (frame.drug == drug) & (frame.event == event)
    return frame[m].set_index("quarter")["reports"]


def quarters_for(drug, min_reports=1):
    n = series(ts, "n_drug", drug)
    q = [x for x in sorted(N_q.index) if x <= LAST]
    nv = n.reindex(q, fill_value=0)
    start = next(i for i, v in enumerate(nv.values) if v >= min_reports)
    return q[start:]


def pair_frame(drug, event, a, n_event):
    q = quarters_for(drug)
    return pd.DataFrame(dict(
        quarter=q, a=a.reindex(q, fill_value=0).values,
        n_drug=series(ts, "n_drug", drug).reindex(q, fill_value=0).values,
        n_event=n_event.reindex(q, fill_value=0).values,
        N=N_q.reindex(q, fill_value=0).values))


def cp_and_inflation(f):
    cp = change_point(f.a.values, f.n_drug.values)
    curve = first_signal_quarter(f[["quarter", "a", "n_drug", "n_event", "N"]])
    k = cp["index"]
    before = curve.iloc[k - 1] if k else None
    ror_before = before.ROR if k else np.nan
    return dict(change_quarter=f.quarter.iloc[k] if k else None, llr=cp["llr"],
                fold_change=cp["fold"], cumulative_ROR_before_change=ror_before,
                signal_before_change=bool(before.signal) if k else False,
                cumulative_ROR_end=curve.ROR.iloc[-1],
                inflation_factor=curve.ROR.iloc[-1] / ror_before if k else np.nan)


# ---- 1. negative controls ----------------------------------------------------------
totals = pd.read_csv(inp.nc_totals)
scored = score_table(totals, cfg["min_cases"], cfg["prr_threshold"], cfg["chi2_threshold"])
rows = []
for _, r in scored.iterrows():
    f = pair_frame(r.drug, r.event, series(nc_ts, "a", r.drug, r.event),
                   series(nc_ts, "n_event", "", r.event))
    res = cp_and_inflation(f)
    rows.append(dict(drug=r.drug, event=r.event, a=r.a, ROR=r.ROR, ROR_lo=r.ROR_lo,
                     ROR_hi=r.ROR_hi, PRR=r.PRR, signal_evans=bool(r.signal_evans), **res))
nc = pd.DataFrame(rows)
nc["flag_surge"] = (nc.fold_change >= c["nc_fold_threshold"]) & \
                   (nc.inflation_factor >= c["nc_inflation_threshold"])
nc["breaks_rule"] = nc.signal_evans | nc.flag_surge
nc.round(4).to_csv(out.negative_controls, index=False)
print(nc.to_string())

# ---- 2. ITS and multiple change points (headline pairs) ----------------------------
its_rows, seg_rows = [], []
for p in c["its_pairs"]:
    d, e, t0q = p["drug"], p["event"], p["interruption"]
    q = quarters_for(d, c["its_min_drug_reports"])
    a = series(ts, "a", d, e).reindex(q, fill_value=0).values
    n = series(ts, "n_drug", d).reindex(q, fill_value=0).values
    t0 = q.index(t0q)
    # Deviation 2 in the protocol: with fewer than 3 reports before the
    # interruption the level change is not estimable (the pre-period rate is ~0).
    if a[:t0].sum() >= 3:
        res = segmented_its(a, n, t0)
    else:
        res = dict(n_periods=len(a), note="not estimable: fewer than 3 reports before interruption")
    its_rows.append(dict(drug=d, event=e, interruption=t0q, external_event=p["external"],
                         first_quarter=q[0], last_quarter=q[-1], pre_periods=t0,
                         post_periods=len(q) - t0, **res))
    for i, s in enumerate(binary_segmentation(a, n, min_fold=c["segmentation_min_fold"],
                                              max_points=c["segmentation_max_points"])):
        seg_rows.append(dict(drug=d, event=e, change_number=i + 1, quarter=q[s["index"]],
                             llr=s["llr"], fold_change=s["fold"],
                             at_external_date=q[s["index"]] == t0q))
its = pd.DataFrame(its_rows)
its["level_change_supported"] = its.level_change_lo.fillna(0) > 1
its.round(4).to_csv(out.its, index=False)
seg = pd.DataFrame(seg_rows)
seg.round(4).to_csv(out.segments, index=False)
print(its[["drug", "event", "interruption", "level_change_RR", "level_change_lo",
           "level_change_hi", "slope_change_RR", "dispersion"]].to_string())
print(seg.to_string())

# ---- 3. deduplicated, suspect-only numerator ---------------------------------------
cases = pd.read_csv(inp.cases, dtype={"companynumb": str, "drug_roles": str})
targeted = pd.read_csv(inp.targeted)
dd = deduplicate(cases)
dd["suspect"] = dd.drug_roles.fillna("").str.split("|").apply(lambda r: bool({"1", "2"} & set(r)))
rows = []
for (d, e), g in dd.groupby(["drug", "event"]):
    t = targeted[(targeted.stratum == "all") & (targeted.drug == d) & (targeted.event == e)].iloc[0]
    for label, a in (("all reports (main)", t.a), ("deduplicated", len(g)),
                     ("deduplicated, suspect only", int(g.suspect.sum()))):
        aa, b, cc, dd_ = two_by_two(a, t.n_drug, t.n_event, t.N)
        r = disproportionality(aa, b, cc, dd_)
        rows.append(dict(drug=d, event=e, numerator=label, a=int(a), ROR=r["ROR"],
                         ROR_lo=r["ROR_lo"], ROR_hi=r["ROR_hi"]))
ds = pd.DataFrame(rows)
ds["robust"] = np.where(ds.numerator.eq("deduplicated, suspect only"), ds.ROR_lo > 1, np.nan)
ds.round(4).to_csv(out.dedup, index=False)
print(ds.to_string())

# ---- 4. Canada Vigilance replication -----------------------------------------------
ca = pd.read_csv(inp.canada)
ca = score_table(ca, cfg["min_cases"], cfg["prr_threshold"], cfg["chi2_threshold"])
fa = pd.read_csv(inp.signals)
fa = fa[fa.stratum == "all"][["drug", "event", "ROR", "ROR_lo", "ROR_hi"]]
ca = ca.merge(fa.add_prefix("FAERS_").rename(columns={"FAERS_drug": "drug",
                                                      "FAERS_event": "event"}),
              on=["drug", "event"], how="left")
# FAERS signal = lower bound of the FAERS ROR above 1. A Canadian signal for a
# pair with no FAERS signal is reported as discordant, not as a replication.
faers_sig = ca.FAERS_ROR_lo > 1
ca["verdict"] = np.select(
    [ca.a < 3, (ca.ROR_lo > 1) & faers_sig, (ca.ROR_lo > 1) & ~faers_sig, faers_sig],
    ["not testable", "replicated", "signal in Canada only (discordant)", "not replicated"],
    "no signal in either")
ca.loc[ca.a < 3, ["ROR", "ROR_lo", "ROR_hi", "PRR", "IC025"]] = np.nan
keep = ["database", "drug", "event", "a", "n_drug", "n_event", "N", "ROR", "ROR_lo",
        "ROR_hi", "PRR", "IC025", "FAERS_ROR", "FAERS_ROR_lo", "FAERS_ROR_hi", "verdict"]
ca[[k for k in keep if k in ca.columns]].round(4).to_csv(out.canada, index=False)
print(ca[[k for k in keep if k in ca.columns]].to_string())

# ---- decisions, as worded in the protocol ------------------------------------------
n_break = int(nc.breaks_rule.sum())
summary = [
    dict(analysis="Negative controls",
         rule="Two or more of 16 combinations meet Evans or show fold >= 5 with inflation >= 3.9",
         result=f"{n_break} of {len(nc)} break the rule",
         decision="method not specific" if n_break >= 2 else "method passes falsification test"),
]
for _, r in its.iterrows():
    if pd.isna(r.level_change_RR):
        summary.append(dict(analysis=f"ITS {r.drug.title()} + {r.event.lower()} at {r.interruption}",
                            rule="Level change 95% CI excludes 1",
                            result=f"{int(series(ts, 'a', r.drug, r.event).pipe(lambda x: x[x.index < r.interruption]).sum())}"
                                   " reports before the date", decision="not estimable"))
        continue
    summary.append(dict(
        analysis=f"ITS {r.drug.title()} + {r.event.lower()} at {r.interruption}",
        rule="Level change 95% CI excludes 1",
        result=f"level RR {r.level_change_RR:.2f} ({r.level_change_lo:.2f} to {r.level_change_hi:.2f})",
        decision="change at external date supported" if r.level_change_supported
        else "no level change at external date"))
for _, r in ds[ds.numerator.eq("deduplicated, suspect only")].iterrows():
    summary.append(dict(
        analysis=f"Dedup suspect {r.drug.title()} + {r.event.lower()}",
        rule="Lower 95% bound above 1",
        result=f"ROR {r.ROR:.1f} ({r.ROR_lo:.1f} to {r.ROR_hi:.1f}), {r.a} cases",
        decision="robust" if r.ROR_lo > 1 else "not robust"))
for _, r in ca[ca.event.isin([p["event"] for p in c["its_pairs"]])].iterrows():
    summary.append(dict(
        analysis=f"Canada {r.drug.title()} + {r.event.lower()}",
        rule="Lower 95% bound above 1, at least 3 cases",
        result=(f"ROR {r.ROR:.1f} ({r.ROR_lo:.1f} to {r.ROR_hi:.1f}), {int(r.a)} cases"
                if r.a >= 3 else f"{int(r.a)} cases"),
        decision=r.verdict))
pd.DataFrame(summary).to_csv(out.summary, index=False)
print(pd.DataFrame(summary).to_string())
