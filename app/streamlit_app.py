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
    return t, s


targeted, screen = load()
drugs = sorted(targeted["drug"].unique())

tab1, tab2, tab3 = st.tabs(["Targeted events", "Untargeted screen", "How to read this"])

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
        e[["a", "n_drug", "PRR", "PRR_lo", "PRR_hi", "ROR", "ROR_lo", "ROR_hi",
           "signal_evans", "signal_ror"]]
        .rename(columns={"a": "reports with drug and event", "n_drug": "reports with drug"})
        .style.format(precision=2),
        use_container_width=True,
    )
    st.caption("Bars show the reporting odds ratio. 1 means 'reported as often as for other drugs'.")
    st.bar_chart(e["ROR"])

with tab2:
    drug = st.selectbox("Drug", drugs, key="screen_drug")
    min_a = st.slider("Minimum number of reports", 3, 500, 20)
    s = screen[(screen.drug == drug) & (screen.a >= min_a) & screen.signal_ror]
    st.dataframe(
        s.sort_values("ROR_lo", ascending=False)[["event", "a", "ROR", "ROR_lo", "ROR_hi", "PRR"]]
        .style.format(precision=2),
        use_container_width=True, height=500,
    )
    st.caption("Ranked by the lower end of the 95% CI. Many top rows are dosing or device "
               "issues, which are real reporting patterns but not pharmacology.")

with tab3:
    st.markdown((ROOT / "docs" / "03_statistics.md").read_text())
