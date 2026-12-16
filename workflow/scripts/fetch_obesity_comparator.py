"""Counts for the obesity-drug comparator: reports that mention a weight-loss
drug (config obesity_comparator_drugs) and NO GLP-1 drug, overall and for
each targeted event. Same window as the main tables."""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src import openfda as fda  # noqa: E402

cfg = snakemake.config  # noqa: F821
out = snakemake.output  # noqa: F821

window = fda.date_filter(cfg["date_start"], cfg["date_end"])
comp = fda.drugs_clause(cfg["obesity_comparator_drugs"])
no_glp1 = "NOT+" + fda.drugs_clause(cfg["drugs"])
events = [e for group in cfg["events"].values() for e in group]

total = fda.total(fda.build_search(window, comp, no_glp1))
rows = [dict(event=e, comp_event=fda.total(fda.build_search(window, comp, no_glp1, fda.event_clause(e))),
             comp_total=total) for e in events]
pd.DataFrame(rows).to_csv(out.counts, index=False)
print("Obesity comparator reports (no GLP-1):", total)
