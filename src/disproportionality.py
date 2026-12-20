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

Bayesian information component (IC), as used by the WHO Uppsala Monitoring
Centre, with the closed-form approximation of Noren et al. (2013):
    expected = (a+b)(a+c) / N
    IC       = log2( (a + 0.5) / (expected + 0.5) )
    IC025    = IC - 3.3 (a+0.5)^-0.5 - 2 (a+0.5)^-1.5      (lower credibility bound)
The +0.5 terms pull estimates from small counts toward 0 (no association).
That "shrinkage" is the point: a pair with 3 reports cannot look as strong
as one with 3,000. Signal if IC025 > 0.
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


def information_component(a, n_drug, n_event, N) -> dict:
    """Shrunk observed-to-expected ratio on the log2 scale, with IC025."""
    a = np.asarray(a, dtype=float)
    expected = np.asarray(n_drug, float) * np.asarray(n_event, float) / np.asarray(N, float)
    ic = np.log2((a + 0.5) / (expected + 0.5))
    ic025 = ic - 3.3 * (a + 0.5) ** -0.5 - 2 * (a + 0.5) ** -1.5
    return dict(expected=expected, IC=ic, IC025=ic025)


def score_table(df: pd.DataFrame, min_cases=3, prr_threshold=2.0,
                chi2_threshold=4.0) -> pd.DataFrame:
    """Add statistics and signal flags to a table with a, n_drug, n_event, N."""
    out = df.copy()
    a, b, c, d = two_by_two(out["a"], out["n_drug"], out["n_event"], out["N"])
    out["b"], out["c"], out["d"] = b.astype(int), c.astype(int), d.astype(int)
    for k, v in disproportionality(a, b, c, d).items():
        out[k] = v
    for k, v in information_component(out["a"], out["n_drug"], out["n_event"], out["N"]).items():
        out[k] = v
    out["signal_ic"] = out["IC025"] > 0
    out["signal_evans"] = ((out["a"] >= min_cases) & (out["PRR"] >= prr_threshold)
                           & (out["chi2_yates"] >= chi2_threshold))
    out["signal_ror"] = (out["a"] >= min_cases) & (out["ROR_lo"] > 1)
    return out


def first_signal_quarter(ts: pd.DataFrame, min_cases=3) -> pd.DataFrame:
    """Time to signal: first quarter the CUMULATIVE ROR rule is met.

    `ts` has columns quarter, a, n_drug, n_event, N holding per-quarter counts
    for one drug/event pair. Counts are summed from the start of the window, so
    each row is the 2x2 table a safety reviewer would have seen at that time.
    """
    c = ts.sort_values("quarter").copy()
    for k in ("a", "n_drug", "n_event", "N"):
        c[k] = c[k].cumsum()
    a, b, cc, d = two_by_two(c["a"], c["n_drug"], c["n_event"], c["N"])
    r = disproportionality(a, b, cc, d)
    c["ROR"], c["ROR_lo"] = r["ROR"], r["ROR_lo"]
    c["signal"] = (c["a"] >= min_cases) & (c["ROR_lo"] > 1)
    return c


def ror_pvalue(a, b, c, d) -> np.ndarray:
    """One-sided p-value for ROR > 1 (Wald test on log ROR), the direction a
    signal rule looks at. Haldane correction as in disproportionality()."""
    from scipy.stats import norm
    a, b, c, d = (np.asarray(x, dtype=float) for x in (a, b, c, d))
    zero = (a == 0) | (b == 0) | (c == 0) | (d == 0)
    a, b, c, d = (np.where(zero, x + 0.5, x) for x in (a, b, c, d))
    z = np.log(a * d / (b * c)) / np.sqrt(1 / a + 1 / b + 1 / c + 1 / d)
    return norm.sf(z)


def bh_qvalues(p) -> np.ndarray:
    """Benjamini-Hochberg false discovery rate q-values."""
    p = np.asarray(p, dtype=float)
    n = len(p)
    order = np.argsort(p)
    ranked = p[order] * n / np.arange(1, n + 1)
    q = np.minimum.accumulate(ranked[::-1])[::-1]
    out = np.empty(n)
    out[order] = np.minimum(q, 1.0)
    return out
