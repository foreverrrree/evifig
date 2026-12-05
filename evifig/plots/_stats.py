"""Small statistics that the plots need to draw themselves.

Pure Python and NumPy, so a figure comes out the same whether or not SciPy is installed.
Nothing here fits a model or tests a hypothesis; these are the summaries a plot shows
(a mean and its confidence interval, a proportion and its Wilson interval).
"""
import math

import numpy as np


def _betacf(a, b, x, max_iter=400, eps=3e-16):
    """Continued fraction for the incomplete beta function (modified Lentz)."""
    tiny = 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, max_iter + 1):
        m2 = 2 * m
        for aa in (m * (b - m) * x / ((qam + m2) * (a + m2)),
                   -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))):
            d = 1.0 + aa * d
            d = 1.0 / (d if abs(d) > tiny else tiny)
            c = 1.0 + aa / c
            c = c if abs(c) > tiny else tiny
            delta = d * c
            h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def betainc(a, b, x):
    """Regularised incomplete beta function I_x(a, b)."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
                     + a * math.log(x) + b * math.log1p(-x))
    if x < (a + 1.0) / (a + b + 2.0):
        return front * _betacf(a, b, x) / a
    return 1.0 - front * _betacf(b, a, 1.0 - x) / b


def t_cdf(t, df):
    tail = 0.5 * betainc(df / 2.0, 0.5, df / (df + t * t))
    return 1.0 - tail if t > 0 else tail


def _bisect(f, p, lo, hi):
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if f(mid) < p:
            lo = mid
        else:
            hi = mid
        if hi - lo < 1e-12:
            break
    return 0.5 * (lo + hi)


def t_ppf(p, df):
    """Quantile of Student's t distribution with ``df`` degrees of freedom."""
    if not 0.0 < p < 1.0:
        raise ValueError("p must be between 0 and 1")
    if p == 0.5:
        return 0.0
    if p < 0.5:
        return -t_ppf(1.0 - p, df)
    hi = 1.0
    while t_cdf(hi, df) < p:
        hi *= 2.0
    return _bisect(lambda t: t_cdf(t, df), p, 0.0, hi)


def norm_cdf(z):
    return 0.5 * math.erfc(-z / math.sqrt(2.0))


def norm_ppf(p):
    if not 0.0 < p < 1.0:
        raise ValueError("p must be between 0 and 1")
    return _bisect(norm_cdf, p, -40.0, 40.0)


Z975 = norm_ppf(0.975)


def mean_interval(values, error="ci95"):
    """Mean of the finite values and the interval drawn around it.

    ``error`` is ``"ci95"`` (t-based 95% confidence interval), ``"sd"`` (mean +/- 1 SD)
    or ``"sem"`` (mean +/- 1 standard error). Returns ``(n, mean, lower, upper)``; the
    interval is NaN when fewer than two values are available.
    """
    v = np.asarray(values, dtype=float)
    v = v[np.isfinite(v)]
    n = len(v)
    if n == 0:
        return 0, math.nan, math.nan, math.nan
    m = float(v.mean())
    if n < 2:
        return n, m, math.nan, math.nan
    sd = float(v.std(ddof=1))
    if error == "sd":
        half = sd
    elif error == "sem":
        half = sd / math.sqrt(n)
    elif error == "ci95":
        half = t_ppf(0.975, n - 1) * sd / math.sqrt(n)
    else:
        raise ValueError("error must be 'ci95', 'sd' or 'sem'")
    return n, m, m - half, m + half


def wilson_interval(k, n, level=0.95):
    """Wilson score interval for k successes in n trials."""
    if n == 0:
        return math.nan, math.nan
    z = norm_ppf(0.5 + level / 2.0)
    p = k / n
    denom = 1.0 + z * z / n
    centre = (p + z * z / (2.0 * n)) / denom
    half = z * math.sqrt(p * (1.0 - p) / n + z * z / (4.0 * n * n)) / denom
    return centre - half, centre + half
