"""Score grouped terms and put each group next to its single headline term."""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.disproportionality import score_table  # noqa: E402

inp, out = snakemake.input, snakemake.output  # noqa: F821
groups = score_table(pd.read_csv(inp.counts))
single = pd.read_csv(inp.signals)[["stratum", "drug", "event", "a", "ROR", "ROR_lo", "ROR_hi"]]
single = single.rename(columns={"event": "headline", "a": "a_single", "ROR": "ROR_single",
                                "ROR_lo": "ROR_single_lo", "ROR_hi": "ROR_single_hi"})
t = groups.merge(single, on=["stratum", "headline", "drug"], how="left")
t["signal_single"] = (t["a_single"] >= 3) & (t["ROR_single_lo"] > 1)
t["same_conclusion"] = t["signal_single"] == t["signal_ror"]
cols = ["group", "headline", "n_terms", "stratum", "drug", "a_single", "ROR_single",
        "ROR_single_lo", "ROR_single_hi", "a", "ROR", "ROR_lo", "ROR_hi", "IC025",
        "signal_single", "signal_ror", "same_conclusion"]
t[cols].round(2).to_csv(out.table, index=False)
print(t[t.stratum == "all"][["group", "drug", "ROR_single", "ROR", "same_conclusion"]].to_string())
