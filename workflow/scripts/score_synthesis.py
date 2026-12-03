"""Step 6: one evidence scorecard per headline signal.

Each line of evidence is turned into a plain verdict using rules written out
below, loosely following the Bradford Hill viewpoints that epidemiologists use
to weigh causation. The rules are deliberately simple and transparent so that
anyone can disagree with a specific threshold.
"""
import pandas as pd

cfg = snakemake.config  # noqa: F821
inp, out = snakemake.input, snakemake.output  # noqa: F821

t = pd.read_csv(inp.targeted).set_index(["stratum", "drug", "event"])
comp = pd.read_csv(inp.comparator).set_index(["drug", "event"])
ic = pd.read_csv(inp.intraclass).set_index(["stratum", "drug", "event"])
rev = pd.read_csv(inp.review).set_index(["drug", "event"])
cp = pd.read_csv(inp.changepoints).set_index(["drug", "event"])
tts = pd.read_csv(inp.tts).set_index(["drug", "event"])
ll = pd.read_csv(inp.leadlag)

S, M, X = "supports", "mixed", "against"
rows = []
for pair in cfg["case_pairs"]:
    d, e = pair["drug"], pair["event"]
    k = (d, e)
    r_all, r_hcp = t.loc[("all", d, e)], t.loc[("hcp", d, e)]
    c, w, v, p, s = comp.loc[k], ic.loc[("all", d, e)], rev.loc[k], cp.loc[k], tts.loc[k]
    w_h = ic.loc[("hcp", d, e)]
    wl = ll[(ll.drug == d) & (ll.event == e) & (ll.attention == "wikipedia")]
    pl = cfg["plausibility"][e]

    def add(criterion, hill, verdict, evidence):
        rows.append(dict(drug=d, event=e, criterion=criterion, bradford_hill=hill,
                         verdict=verdict, evidence=evidence))

    add("Strength", "Strength",
        S if r_all.IC025 > 1 else M if r_all.IC025 > 0 else X,
        f"ROR {r_all.ROR:.1f} (95% CI {r_all.ROR_lo:.1f} to {r_all.ROR_hi:.1f}); IC025 {r_all.IC025:.2f}")
    add("Health-professional reports", "Consistency",
        S if r_hcp.ROR_lo > 1 else X,
        f"ROR {r_hcp.ROR:.1f} (lower CI {r_hcp.ROR_lo:.1f}) from {int(r_hcp.a)} clinician reports")
    add("Diabetes-drug comparator", "Consistency",
        S if c.ROR_lo_vs_diabetes_drugs > 1 else X,
        f"ROR {c.ROR_vs_diabetes_drugs:.1f} (lower CI {c.ROR_lo_vs_diabetes_drugs:.1f}) vs DPP-4 and SGLT2")
    spec_all, spec_h = w.ROR_lo_intraclass > 1, w_h.ROR_lo_intraclass > 1
    add("Within GLP-1 class", "Specificity",
        S if spec_all and spec_h else M if spec_all or spec_h else X,
        f"ROR {w.ROR_intraclass:.1f} vs other GLP-1 drugs (clinicians only {w_h.ROR_intraclass:.1f})")
    pre = bool(p.signal_before_change)
    add("Present before the reporting surge", "Temporality",
        S if pre else X,
        (f"Surge from {p.change_quarter}; ROR just before it {p.cumulative_ROR_before_change:.1f} "
         f"(lower CI {p.cumulative_ROR_lo_before_change:.1f}); stable signal since "
         f"{s.stable_signal_quarter if isinstance(s.stable_signal_quarter, str) else 'never'}"))
    add("Attention-driven reporting", "Temporality",
        X if (len(wl) and wl.granger_attention_to_reports_p.iloc[0] < 0.05) else M,
        (f"Wikipedia attention {'predicts' if wl.granger_attention_to_reports_p.iloc[0] < 0.05 else 'does not predict'} reports "
         f"(Granger p{'<0.001' if wl.granger_attention_to_reports_p.iloc[0] < 0.001 else '=' + format(wl.granger_attention_to_reports_p.iloc[0], '.3f')}); "
         f"peak correlation at lag {int(wl.peak_lag_months.iloc[0])} months") if len(wl) else "no data")
    add("Case quality", "Coherence",
        S if v.pct_suspect >= 90 and v.pct_hcp >= 30 else M if v.pct_suspect >= 90 else X,
        f"{v.after_dedup:.0f} cases after removing {v.duplicates_removed:.0f} duplicates; "
        f"{v.pct_suspect:.0f}% drug as suspect; {v.pct_hcp:.0f}% from clinicians")
    add("Alternative drug explanations", "Coherence",
        S if v.pct_with_confounder_drug < 10 else M if v.pct_with_confounder_drug < 25 else X,
        f"{v.pct_with_confounder_drug:.0f}% of cases also list a drug known to cause or mimic the event")
    tpat, tpat0 = str(v.tto_pattern), str(v.tto_pattern_no_day0)
    add("Time to onset", "Temporality",
        S if tpat.startswith("early") and tpat0.startswith("early") else M,
        f"median {v.tto_median_days:.0f} days (n={v.tto_n:.0f}); Weibull shape "
        f"{v.weibull_shape:.2f} ({v.weibull_shape_lo:.2f} to {v.weibull_shape_hi:.2f}); "
        f"without same-day onsets {v.weibull_shape_no_day0:.2f} "
        f"({v.weibull_shape_no_day0_lo:.2f} to {v.weibull_shape_no_day0_hi:.2f}), {tpat0}")
    add("Biological plausibility (expert)", "Plausibility",
        {"strong": S, "moderate": M, "weak": X}[pl["grade"]], pl["reason"])

sc = pd.DataFrame(rows)
sc.to_csv(out.scorecard, index=False)
summ = sc.pivot_table(index=["drug", "event"], columns="verdict", values="criterion",
                      aggfunc="count", fill_value=0).reset_index()
summ.to_csv(out.summary, index=False)
print(summ.to_string())
