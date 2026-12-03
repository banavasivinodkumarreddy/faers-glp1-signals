"""Disproportionality statistics for spontaneous adverse event reports.

Every drug/event pair becomes a 2x2 table of REPORT counts:

                       event E      all other events
    drug D               a                b            a + b = n_drug
    all other drugs      c                d
                       a + c = n_event                 a+b+c+d = N

PRR  (proportional reporting ratio) = [a / (a+b)] / [c / (c+d)]
     "Among reports for D, what share mention E, compared with the same share
      among reports for every other drug?"

ROR  (reporting odds ratio) = (a/b) / (c/d) = ad / bc
     Same idea, written as an odds ratio.

95% confidence intervals use the usual log-scale normal approximation:
    SE(ln PRR) = sqrt(1/a - 1/(a+b) + 1/c - 1/(c+d))
    SE(ln ROR) = sqrt(1/a + 1/b + 1/c + 1/d)

A pair is flagged as a SIGNAL OF DISPROPORTIONATE REPORTING when:
    Evans rule (PRR):  a >= 3, PRR >= 2, chi-square (Yates) >= 4
    ROR rule:          a >= 3, lower 95% CI of ROR > 1
A signal is a reason to look closer, never proof that the drug causes the event.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

Z95 = 1.959963984540054


def two_by_two(a, n_drug, n_event, N):
    """Turn the four downloaded totals into the cells a, b, c, d."""
    a = np.asarray(a, dtype=float)
    b = np.asarray(n_drug, dtype=float) - a
    c = np.asarray(n_event, dtype=float) - a
    d = np.asarray(N, dtype=float) - a - b - c
    if np.any(np.array([b, c, d]) < 0):
        raise ValueError("Counts are inconsistent: a cell came out negative.")
    return a, b, c, d


def disproportionality(a, b, c, d, haldane: bool = True) -> dict:
    """PRR, ROR, their 95% CIs and the Yates chi-square for 2x2 tables.

    If any cell is zero and `haldane` is True, 0.5 is added to every cell of
    that table (Haldane-Anscombe correction) so the ratios stay finite.
    """
    a, b, c, d = (np.asarray(x, dtype=float) for x in (a, b, c, d))
    zero = (a == 0) | (b == 0) | (c == 0) | (d == 0)
    if haldane:
        a, b, c, d = (np.where(zero, x + 0.5, x) for x in (a, b, c, d))

    with np.errstate(divide="ignore", invalid="ignore"):
        prr = (a / (a + b)) / (c / (c + d))
        se_prr = np.sqrt(1 / a - 1 / (a + b) + 1 / c - 1 / (c + d))
        ror = (a * d) / (b * c)
        se_ror = np.sqrt(1 / a + 1 / b + 1 / c + 1 / d)

        n = a + b + c + d
        num = n * (np.abs(a * d - b * c) - n / 2) ** 2
        den = (a + b) * (c + d) * (a + c) * (b + d)
        chi2 = np.where(np.abs(a * d - b * c) > n / 2, num / den, 0.0)

    return dict(
        PRR=prr,
        PRR_lo=np.exp(np.log(prr) - Z95 * se_prr),
        PRR_hi=np.exp(np.log(prr) + Z95 * se_prr),
        ROR=ror,
        ROR_lo=np.exp(np.log(ror) - Z95 * se_ror),
        ROR_hi=np.exp(np.log(ror) + Z95 * se_ror),
        chi2_yates=chi2,
        haldane_applied=zero if haldane else np.zeros_like(zero),
    )


def score_table(df: pd.DataFrame, min_cases=3, prr_threshold=2.0,
                chi2_threshold=4.0) -> pd.DataFrame:
    """Add statistics and signal flags to a table with a, n_drug, n_event, N."""
    out = df.copy()
    a, b, c, d = two_by_two(out["a"], out["n_drug"], out["n_event"], out["N"])
    out["b"], out["c"], out["d"] = b.astype(int), c.astype(int), d.astype(int)
    for k, v in disproportionality(a, b, c, d).items():
        out[k] = v
    out["signal_evans"] = ((out["a"] >= min_cases) & (out["PRR"] >= prr_threshold)
                           & (out["chi2_yates"] >= chi2_threshold))
    out["signal_ror"] = (out["a"] >= min_cases) & (out["ROR_lo"] > 1)
    return out
