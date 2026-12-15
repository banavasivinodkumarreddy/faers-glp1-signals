"""Empirical Bayes Geometric Mean (EBGM), the FDA's MGPS measure.

DuMouchel (1999). For each drug-event cell, n = observed reports and
E = n_drug * n_event / N = reports expected if drug and event were unrelated.
The true ratio lambda = n / E gets a prior that is a mix of two gamma
distributions, fitted to all cells at once:

    lambda ~ p * Gamma(a1, b1) + (1 - p) * Gamma(a2, b2)

so n is a mix of two negative binomials. The posterior for each cell is
again a gamma mix. EBGM is its geometric mean and EB05 its 5th percentile.
The usual signal rule is EB05 >= 2. Small counts are pulled towards the
middle of the prior ("shrinkage"); large counts barely move.
"""
import numpy as np
from scipy import optimize, special, stats


def _nb_logpmf(n, E, a, b):
    # n ~ NegBin with size a and prob b / (b + E)
    return (special.gammaln(a + n) - special.gammaln(a) - special.gammaln(n + 1)
            + a * np.log(b / (b + E)) + n * np.log(E / (b + E)))


def fit_prior(n, E, start=(0.2, 0.1, 2.0, 4.0, 1 / 3)):
    """Maximum-likelihood fit of (a1, b1, a2, b2, p). Returns a dict."""
    n, E = np.asarray(n, float), np.asarray(E, float)

    def unpack(x):
        a1, b1, a2, b2 = np.exp(x[:4])
        return a1, b1, a2, b2, special.expit(x[4])

    def nll(x):
        a1, b1, a2, b2, p = unpack(x)
        l1 = np.log(p) + _nb_logpmf(n, E, a1, b1)
        l2 = np.log1p(-p) + _nb_logpmf(n, E, a2, b2)
        return -np.logaddexp(l1, l2).sum()

    x0 = np.r_[np.log(start[:4]), special.logit(start[4])]
    res = optimize.minimize(nll, x0, method="Nelder-Mead",
                            options=dict(maxiter=20000, maxfev=20000, xatol=1e-8, fatol=1e-8))
    a1, b1, a2, b2, p = unpack(res.x)
    return dict(a1=a1, b1=b1, a2=a2, b2=b2, p=p, converged=bool(res.success), nll=res.fun)


def posterior(n, E, prior, q=0.05):
    """EBGM and lower/upper credible limits (EB05, EB95) for each cell."""
    n, E = np.asarray(n, float), np.asarray(E, float)
    a1, b1, a2, b2, p = (prior[k] for k in ("a1", "b1", "a2", "b2", "p"))
    l1 = np.log(p) + _nb_logpmf(n, E, a1, b1)
    l2 = np.log1p(-p) + _nb_logpmf(n, E, a2, b2)
    Q = np.exp(l1 - np.logaddexp(l1, l2))          # weight of component 1
    s1, r1, s2, r2 = a1 + n, b1 + E, a2 + n, b2 + E  # posterior shapes and rates
    eblog = Q * (special.digamma(s1) - np.log(r1)) + (1 - Q) * (special.digamma(s2) - np.log(r2))

    def quantile(i, prob):
        cdf = lambda x: (Q[i] * stats.gamma.cdf(x, s1[i], scale=1 / r1[i])
                         + (1 - Q[i]) * stats.gamma.cdf(x, s2[i], scale=1 / r2[i])) - prob
        lo, hi = 1e-8, 10.0
        while cdf(hi) < 0:
            hi *= 10
        return optimize.brentq(cdf, lo, hi, xtol=1e-10)

    eb05 = np.array([quantile(i, q) for i in range(len(n))])
    eb95 = np.array([quantile(i, 1 - q) for i in range(len(n))])
    return dict(EBGM=np.exp(eblog), EB05=eb05, EB95=eb95)
