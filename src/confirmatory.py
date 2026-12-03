"""Confirmatory methods pre-specified in paper/protocol.md.

1. Segmented quasi-Poisson regression (interrupted time series) with an offset.
2. Multiple change points by binary segmentation with a BIC rule.
Both are written with numpy only so every step can be read and tested.
"""
import numpy as np
from scipy import stats

from .validation import change_point


# ------------------------------------------------------------ Poisson GLM --
def poisson_glm(y, X, offset, max_iter=100, tol=1e-10):
    """Poisson regression with log link, fitted by iteratively reweighted least squares.

    Returns coefficients, their quasi-Poisson standard errors and the
    dispersion. Quasi-Poisson keeps the Poisson point estimates but scales the
    variance by the Pearson chi-square over its degrees of freedom, because
    report counts vary far more than a pure Poisson would allow.
    """
    y, X, offset = np.asarray(y, float), np.asarray(X, float), np.asarray(offset, float)
    beta = np.zeros(X.shape[1])
    beta[0] = np.log(max(y.sum(), 0.5) / np.exp(offset).sum())
    for _ in range(max_iter):
        eta = offset + X @ beta
        mu = np.exp(eta)
        z = eta - offset + (y - mu) / mu        # working response
        W = mu                                  # working weights
        XtW = X.T * W
        new = np.linalg.solve(XtW @ X, XtW @ z)
        if np.max(np.abs(new - beta)) < tol:
            beta = new
            break
        beta = new
    mu = np.exp(offset + X @ beta)
    dof = max(len(y) - X.shape[1], 1)
    dispersion = max(float(np.sum((y - mu) ** 2 / mu) / dof), 1.0)
    cov = np.linalg.inv((X.T * mu) @ X) * dispersion
    return beta, np.sqrt(np.diag(cov)), dispersion, dof


def segmented_its(a, n, t0):
    """Interrupted time series for counts a_t with denominator n_t.

    log E[a_t] = log n_t + b0 + b1 t + b2 post_t + b3 (t - t0) post_t
    t0 is the index of the first post-interruption period.
    Returns rate ratios for the level change exp(b2) and the slope change
    exp(b3), each with a 95% CI (t distribution on the residual degrees of
    freedom) and a p value, plus the pre-interruption trend exp(b1).
    """
    a, n = np.asarray(a, float), np.asarray(n, float)
    t = np.arange(len(a), dtype=float)
    post = (t >= t0).astype(float)
    X = np.column_stack([np.ones_like(t), t, post, (t - t0) * post])
    beta, se, disp, dof = poisson_glm(a, X, np.log(n))
    q = stats.t.ppf(0.975, dof)
    out = dict(dispersion=disp, dof=dof, n_periods=len(a))
    for name, j in (("pre_trend", 1), ("level_change", 2), ("slope_change", 3)):
        out[f"{name}_RR"] = float(np.exp(beta[j]))
        out[f"{name}_lo"] = float(np.exp(beta[j] - q * se[j]))
        out[f"{name}_hi"] = float(np.exp(beta[j] + q * se[j]))
        out[f"{name}_p"] = float(2 * stats.t.sf(abs(beta[j] / se[j]), dof))
    return out


# -------------------------------------------------- binary segmentation --
def binary_segmentation(a, n, min_seg=2, min_fold=1.5, max_points=3):
    """Several change points in a reporting proportion a/n.

    Repeatedly take the segment whose best single split is strongest, and
    keep the split only if (1) twice the log-likelihood gain exceeds 2 log(Q),
    a BIC penalty for the 2 new parameters (new proportion, split location)
    with Q periods in that segment, and (2) the proportion changes at least
    `min_fold` times in either direction. Stops at `max_points`.
    Returns a sorted list of dicts with the split index, gain and fold change.
    """
    a, n = np.asarray(a, float), np.asarray(n, float)
    segments, found = [(0, len(a))], []
    while len(found) < max_points:
        best = None
        for s, e in segments:
            if e - s < 2 * min_seg:
                continue
            cp = change_point(a[s:e], n[s:e], min_seg=min_seg)
            if cp["index"] is None:
                continue
            fold = cp["fold"]
            big = np.isfinite(fold) and (fold >= min_fold or fold <= 1 / min_fold) \
                or (not np.isfinite(fold))
            if cp["llr"] > 2 * np.log(e - s) and big and (best is None or cp["llr"] > best[2]):
                best = (s, e, cp["llr"], s + cp["index"], fold)
        if best is None:
            break
        s, e, llr, k, fold = best
        segments.remove((s, e))
        segments += [(s, k), (k, e)]
        found.append(dict(index=k, llr=llr, fold=fold))
    return sorted(found, key=lambda d: d["index"])
