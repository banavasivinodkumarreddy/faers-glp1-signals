"""Interactive explorer for the GLP-1 FAERS disproportionality results.

Run locally:  streamlit run app/streamlit_app.py
It only reads the CSV files produced by the Snakemake pipeline.
"""
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "results" / "tables"

st.set_page_config(page_title="GLP-1 FAERS signals", layout="wide")
st.title("GLP-1 drugs in FAERS: disproportionality explorer")
st.warning(
    "These are reporting patterns in a voluntary database, not risks. A signal means an "
    "event is reported more often than expected, which can come from bias, media attention "
    "or the underlying disease. Nothing here is medical advice.",
)


@st.cache_data
def load():
    t = pd.read_csv(TABLES / "targeted_signals.csv")
    s = pd.read_csv(TABLES / "screen_signals.csv")
    c = pd.read_csv(TABLES / "comparator_signals.csv")
    tts = pd.read_csv(TABLES / "time_to_signal.csv")
    curves = pd.read_csv(TABLES / "cumulative_ror_by_quarter.csv")
    return t, s, c, tts, curves


targeted, screen, comparator, tts, curves = load()
drugs = sorted(targeted["drug"].unique())

tab6, tab7, tab8, tab1, tab4, tab5, tab2, tab3 = st.tabs(["Signal validation", "Confirmatory tests",
                                             "Sensitivity checks",
                                             "Targeted events",
                                             "Diabetes-drug comparator", "Time to signal",
                                             "Untargeted screen", "How to read this"])

with tab6:
    st.markdown("Five headline signals checked ten ways. **Did public attention create the "
                "signal, or only amplify it?** Full method in docs/06_signal_validation.md.")
    sc = pd.read_csv(TABLES / "evidence_scorecard.csv")
    cp = pd.read_csv(TABLES / "change_points.csv")
    st.dataframe(cp[["drug", "event", "change_quarter", "cumulative_ROR_before_change",
                     "signal_before_change", "cumulative_ROR_end", "inflation_factor"]]
                 .style.format(precision=2), width="stretch")
    pair = st.selectbox("Signal", (sc.drug + " + " + sc.event).unique())
    d6, e6 = pair.split(" + ", 1)
    icon = {"supports": "✅", "mixed": "🟡", "against": "❌"}
    for _, r in sc[(sc.drug == d6) & (sc.event == e6)].iterrows():
        st.markdown(f"{icon[r.verdict]} **{r.criterion}** ({r.bradford_hill}): {r.evidence}")

with tab7:
    st.markdown("Four tests written into **paper/protocol.md** before they were run: negative "
                "controls, interrupted time series at fixed external dates, a deduplicated "
                "suspect-only recount and replication in Canada Vigilance. See docs/07_confirmatory.md.")
    st.dataframe(pd.read_csv(TABLES / "confirmatory_summary.csv"), width="stretch")
    st.image(str(TABLES.parent / "figures" / "fig14_negative_controls_replication.png"))
    st.image(str(TABLES.parent / "figures" / "fig15_interrupted_time_series.png"))

with tab8:
    st.markdown("Three more ways to break a signal: related terms grouped, the FDA's EBGM "
                "measure, and people on weight-loss-only drugs as the comparator. "
                "See docs/08_sensitivity_checks.md.")
    d8 = st.selectbox("Drug", drugs, index=drugs.index("SEMAGLUTIDE"), key="d8")
    st.subheader("Grouped MedDRA terms")
    g = pd.read_csv(TABLES / "term_group_sensitivity.csv")
    st.dataframe(g[(g.drug == d8) & (g.stratum == "all")][
        ["group", "n_terms", "a_single", "ROR_single", "a", "ROR", "ROR_lo", "ROR_hi",
         "same_conclusion"]].style.format(precision=2), width="stretch")
    st.subheader("EBGM (signal if EB05 is at least 2)")
    eb = pd.read_csv(TABLES / "ebgm_targeted.csv")
    st.dataframe(eb[eb.drug == d8][["event", "a", "E", "EBGM", "EB05", "EB95", "signal_ebgm",
                                    "ROR", "signal_ror"]].style.format(precision=2),
                 width="stretch")
    st.subheader("Weight-loss drug comparator")
    ob = pd.read_csv(TABLES / "comparator_obesity.csv")
    st.dataframe(ob[ob.drug == d8][["event", "a", "ROR_vs_diabetes_drugs", "comparator_events",
                                    "ROR_vs_obesity_drugs", "ROR_lo_vs_obesity_drugs",
                                    "ROR_hi_vs_obesity_drugs", "signal_vs_obesity_drugs",
                                    "zero_cell_corrected"]].style.format(precision=2),
                 width="stretch")
    st.caption("Rows with zero_cell_corrected = True had no comparator cases; read only the lower limit.")

with tab1:
    c1, c2 = st.columns(2)
    stratum = c1.radio("Reports included", ["all", "hcp"], horizontal=True,
                       format_func=lambda s: "All reporters" if s == "all" else "Health professionals only")
    pick = c2.multiselect("Drugs", drugs, default=drugs)
    d = targeted[(targeted.stratum == stratum) & targeted.drug.isin(pick)]
    event = st.selectbox("Event", d["event"].unique())
    e = d[d.event == event].set_index("drug")
    st.subheader(f"{event.capitalize()}")
    st.dataframe(
        e[["a", "n_drug", "PRR", "PRR_lo", "PRR_hi", "ROR", "ROR_lo", "ROR_hi", "IC025",
           "signal_evans", "signal_ror", "signal_ic"]]
        .rename(columns={"a": "reports with drug and event", "n_drug": "reports with drug"})
        .style.format(precision=2),
        width="stretch",
    )
    st.caption("Bars show the reporting odds ratio. 1 means 'reported as often as for other drugs'.")
    st.bar_chart(e["ROR"])

with tab4:
    st.markdown("Same drug reports, but compared only with reports for **DPP-4 and SGLT2 "
                "inhibitors** (other diabetes drugs). If a signal disappears here, the "
                "disease being treated is a likely explanation.")
    ev = st.selectbox("Event", comparator["event"].unique(), key="comp_event")
    st.dataframe(comparator[comparator.event == ev].set_index("drug")[
        ["a", "ROR_all_drugs", "ROR_lo_all_drugs", "ROR_vs_diabetes_drugs",
         "ROR_lo_vs_diabetes_drugs", "ROR_hi_vs_diabetes_drugs", "signal_vs_diabetes_drugs"]]
        .style.format(precision=2), width="stretch")

with tab5:
    st.markdown("Rebuilding the 2x2 table quarter by quarter shows when routine monitoring "
                "would **first** have flagged each pair (cumulative ROR lower CI above 1, "
                "at least 3 reports). Data start in 2015.")
    c1, c2 = st.columns(2)
    d5 = c1.selectbox("Drug", drugs, key="tts_drug")
    e5 = c2.selectbox("Event", curves["event"].unique(), key="tts_event")
    cur = curves[(curves.drug == d5) & (curves.event == e5)].set_index("quarter")
    st.line_chart(cur[["ROR_lo"]].rename(columns={"ROR_lo": "cumulative ROR, lower 95% CI"}))
    row = tts[(tts.drug == d5) & (tts.event == e5)].iloc[0]
    st.write(f"First flagged: **{row.first_signal_quarter if isinstance(row.first_signal_quarter, str) else 'never'}**")
    st.dataframe(tts[tts.drug == d5].set_index("event"), width="stretch")

with tab2:
    drug = st.selectbox("Drug", drugs, key="screen_drug")
    min_a = st.slider("Minimum number of reports", 3, 500, 20)
    s = screen[(screen.drug == drug) & (screen.a >= min_a) & screen.signal_ror]
    st.dataframe(
        s.sort_values("ROR_lo", ascending=False)[["event", "a", "ROR", "ROR_lo", "ROR_hi", "PRR"]]
        .style.format(precision=2),
        width="stretch", height=500,
    )
    st.caption("Ranked by the lower end of the 95% CI. Many top rows are dosing or device "
               "issues, which are real reporting patterns but not pharmacology.")

with tab3:
    st.markdown((ROOT / "docs" / "03_statistics.md").read_text())
