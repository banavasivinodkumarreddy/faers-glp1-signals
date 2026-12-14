"""Counts for grouped MedDRA terms (sensitivity analysis).

Single Preferred Terms can split one clinical idea across several codes
(for example "Ileus" and "Ileus paralytic"). Here each group in
config term_groups is searched as ANY of its terms, so a report is counted
once however many of the terms it carries. Same window, drugs and strata as
the main 2x2 tables.
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src import openfda as fda  # noqa: E402

cfg = snakemake.config  # noqa: F821
out = snakemake.output  # noqa: F821

window = fda.date_filter(cfg["date_start"], cfg["date_end"])
strata = {"all": None, "hcp": fda.HCP_FILTER}
N = {s: fda.total(fda.build_search(window, f)) for s, f in strata.items()}
n_drug = {(s, d): fda.total(fda.build_search(window, f, fda.drug_clause(d)))
          for s, f in strata.items() for d in cfg["drugs"]}

rows = []
for group, g in cfg["term_groups"].items():
    clause = fda.events_clause(g["terms"])
    for s, f in strata.items():
        n_evt = fda.total(fda.build_search(window, f, clause))
        for d in cfg["drugs"]:
            a = fda.total(fda.build_search(window, f, fda.drug_clause(d), clause))
            rows.append(dict(group=group, headline=g["headline"], n_terms=len(g["terms"]),
                             stratum=s, drug=d, a=a, n_drug=n_drug[(s, d)],
                             n_event=n_evt, N=N[s]))
    print(f"{group}: done")
pd.DataFrame(rows).to_csv(out.counts, index=False)
