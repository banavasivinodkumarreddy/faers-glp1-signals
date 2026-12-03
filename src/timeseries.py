"""Small time-series tools for the attention analysis (no extra dependencies)."""
from __future__ import annotations

import numpy as np
from scipy import stats


def prep(x) -> np.ndarray:
    """log(1+x) then first difference: removes trend so that two series that
    both simply grow over time do not look correlated (spurious correlation)."""
    return np.diff(np.log1p(np.asarray(x, float)))


def cross_correlation(x, y, max_lag: int = 6) -> list[dict]:
    """Correlation of x(t) with y(t + lag). A peak at a POSITIVE lag means
    changes in x come BEFORE changes in y."""
    x, y = prep(x), prep(y)
    out = []
    for lag in range(-max_lag, max_lag + 1):
        if lag >= 0:
            a, b = x[: len(x) - lag], y[lag:]
        else:
            a, b = x[-lag:], y[: len(y) + lag]
        r = np.corrcoef(a, b)[0, 1] if len(a) > 3 and a.std() > 0 and b.std() > 0 else np.nan
        out.append(dict(lag=lag, r=r, n=len(a), ci95=1.96 / np.sqrt(len(a))))
    return out


def granger_f(x, y, p: int = 3) -> dict:
    """Does the past of x improve prediction of y beyond y's own past?

    Compares two least-squares models on the differenced log series:
        restricted:   y_t ~ y_{t-1..t-p}
        unrestricted: y_t ~ y_{t-1..t-p} + x_{t-1..t-p}
    with an F-test. "Granger causality" only means "helps predict"; it is not
    causation in the everyday sense.
    """
    x, y = prep(x), prep(y)
    T = len(y)
    Y = y[p:]
    lag = lambda s: np.column_stack([s[p - k: T - k] for k in range(1, p + 1)])  # noqa: E731
    Xr = np.column_stack([np.ones(T - p), lag(y)])
    Xu = np.column_stack([Xr, lag(x)])
    rss = lambda X: float(np.sum((Y - X @ np.linalg.lstsq(X, Y, rcond=None)[0]) ** 2))  # noqa: E731
    rss_r, rss_u = rss(Xr), rss(Xu)
    df1, df2 = p, (T - p) - Xu.shape[1]
    F = ((rss_r - rss_u) / df1) / (rss_u / df2)
    return dict(F=F, p_value=float(stats.f.sf(F, df1, df2)), lags=p, n=T - p)
