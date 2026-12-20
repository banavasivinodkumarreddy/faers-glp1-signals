"""Multiple-testing check: Benjamini-Hochberg false discovery rate over
every drug-event pair tested (targeted events plus the untargeted screen,
all reports). A pair keeps its signal if q < 0.05 as well as the ROR rule."""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.disproportionality import bh_qvalues, ror_pvalue  # noqa: E402

inp, out = snakemake.input, snakemake.output  # noqa: F821
t = pd.read_csv(inp.targeted).assign(source="targeted")
s = pd.read_csv(inp.screen).assign(source="screen")
x = pd.concat([t, s])
x = x[x.stratum == "all"].drop_duplicates(["drug", "event"]).reset_index(drop=True)
x["p_one_sided"] = ror_pvalue(x.a, x.b, x.c, x.d)
x["q_bh"] = bh_qvalues(x.p_one_sided)
x["signal_ror_fdr"] = x.signal_ror & (x.q_bh < 0.05)
x["lost_after_fdr"] = x.signal_ror & ~x.signal_ror_fdr
cols = ["source", "drug", "event", "a", "ROR", "ROR_lo", "p_one_sided", "q_bh",
        "signal_ror", "signal_ror_fdr", "lost_after_fdr"]
x[cols].to_csv(out.table, index=False, float_format="%.4g")
print(len(x), "pairs;", int(x.signal_ror.sum()), "ROR signals;",
      int(x.lost_after_fdr.sum()), "lost after FDR")
print(x[x.lost_after_fdr][["source", "drug", "event", "a", "ROR", "ROR_lo", "q_bh"]].to_string())
