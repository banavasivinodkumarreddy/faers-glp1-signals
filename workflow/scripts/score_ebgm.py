"""EBGM (FDA MGPS) next to ROR and IC for every cell we have counts for.

The prior is fitted to all cells available here (the untargeted screen plus
the targeted events, "all" reports). The FDA fits it to every drug-event
pair in FAERS, which the free openFDA API cannot supply, so our EBGM is an
approximation; with large counts it is close to observed / expected anyway.
"""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.ebgm import fit_prior, posterior  # noqa: E402

inp, out = snakemake.input, snakemake.output  # noqa: F821
cells = pd.concat([pd.read_csv(inp.screen), pd.read_csv(inp.targeted)])
cells = cells[cells.stratum == "all"].drop_duplicates(["drug", "event"]).reset_index(drop=True)
cells["E"] = cells.n_drug * cells.n_event / cells.N
prior = fit_prior(cells.a, cells.E)
for k, v in posterior(cells.a, cells.E, prior).items():
    cells[k] = v
cells["obs_exp"] = cells.a / cells.E
cells["signal_ebgm"] = cells.EB05 >= 2

sig = pd.read_csv(inp.signals)
sig = sig[sig.stratum == "all"][["drug", "event", "ROR", "ROR_lo", "IC025", "signal_ror"]]
t = cells.merge(sig, on=["drug", "event"], how="inner")
cols = ["drug", "event", "a", "E", "obs_exp", "EBGM", "EB05", "EB95", "signal_ebgm",
        "ROR", "ROR_lo", "IC025", "signal_ror"]
t[cols].round(3).to_csv(out.table, index=False)
json.dump({k: (round(v, 6) if isinstance(v, float) else v) for k, v in prior.items()},
          open(out.prior, "w"), indent=2)
print(prior)
print(pd.crosstab(t.signal_ror, t.signal_ebgm))
