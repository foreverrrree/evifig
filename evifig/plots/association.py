"""Two measurements on the same participants: correlation and agreement."""
import math

import numpy as np

from ._common import as_float, same_length, small_pt
from ._stats import Z975, t_ppf


def _ranks(x):
    order = np.argsort(x, kind="mergesort")
    r = np.empty(len(x))
    r[order] = np.arange(1, len(x) + 1)
    for v in np.unique(x):  # average ranks for ties
        m = x == v
        if m.sum() > 1:
            r[m] = r[m].mean()
    return r


def correlation_plot(ax, x, y, *, method="pearson", fit=True, ci=True, color=None,
                     line_color="black", annotate=True, point_size=9, loc="upper left"):
    """Scatter plot with the least-squares line and its 95% confidence band.

    ``method`` sets the coefficient written on the plot: ``"pearson"`` (r) or
    ``"spearman"`` (rho, on ranks). The fitted line is ordinary least squares either way.
    Pairs with a missing value are dropped. Returns ``{"n", "r", "slope", "intercept"}``.
    """
    x = as_float("x", x)
    y = as_float("y", y)
    same_length(x=x, y=y)
    keep = np.isfinite(x) & np.isfinite(y)
    x, y = x[keep], y[keep]
    n = len(x)
    if n < 3:
        raise ValueError("a correlation plot needs at least three complete pairs")
    ax.scatter(x, y, s=point_size, color=color or "#0072B2", alpha=0.7, linewidths=0, zorder=2)
    if method == "pearson":
        r = float(np.corrcoef(x, y)[0, 1])
        name = "r"
    elif method == "spearman":
        r = float(np.corrcoef(_ranks(x), _ranks(y))[0, 1])
        name = "ρ"
    else:
        raise ValueError("method must be 'pearson' or 'spearman'")
    slope, intercept = np.polyfit(x, y, 1)
    if fit:
        gx = np.linspace(x.min(), x.max(), 100)
        gy = intercept + slope * gx
        if ci:
            resid = y - (intercept + slope * x)
            s = math.sqrt(float(resid @ resid) / (n - 2))
            sxx = float(((x - x.mean()) ** 2).sum())
            half = t_ppf(0.975, n - 2) * s * np.sqrt(1.0 / n + (gx - x.mean()) ** 2 / sxx)
            ax.fill_between(gx, gy - half, gy + half, color=line_color, alpha=0.12,
                            linewidth=0, zorder=1)
        ax.plot(gx, gy, color=line_color, lw=0.9, zorder=3)
    if annotate:
        xa, ha = (0.03, "left") if "left" in loc else (0.97, "right")
        ya, va = (0.97, "top") if "upper" in loc else (0.03, "bottom")
        ax.text(xa, ya, f"{name} = {r:.2f}, n = {n}", transform=ax.transAxes, ha=ha, va=va)
    return {"n": n, "r": r, "slope": float(slope), "intercept": float(intercept)}


def bland_altman_plot(ax, a, b, *, percent=False, color=None, line_color="black",
                      annotate=True, point_size=9, decimals=2):
    """Difference against mean of two methods, with the bias and 95% limits of agreement.

    Differences are ``a - b`` (or ``100 * (a - b) / mean`` with ``percent=True``). The
    limits are bias +/- 1.96 SD of the differences (Bland and Altman 1986). Returns
    ``{"n", "bias", "sd", "lower", "upper"}``.
    """
    a = as_float("a", a)
    b = as_float("b", b)
    same_length(a=a, b=b)
    keep = np.isfinite(a) & np.isfinite(b)
    a, b = a[keep], b[keep]
    n = len(a)
    if n < 3:
        raise ValueError("a Bland-Altman plot needs at least three complete pairs")
    mean = (a + b) / 2.0
    diff = a - b
    if percent:
        if np.any(mean == 0):
            raise ValueError("percent differences need non-zero means")
        diff = 100.0 * diff / mean
    bias = float(diff.mean())
    sd = float(diff.std(ddof=1))
    lo, hi = bias - Z975 * sd, bias + Z975 * sd
    ax.scatter(mean, diff, s=point_size, color=color or "#0072B2", alpha=0.7, linewidths=0,
               zorder=2)
    ax.axhline(bias, color=line_color, lw=0.9, zorder=3)
    for lim in (lo, hi):
        ax.axhline(lim, color=line_color, lw=0.7, ls="--", zorder=3)
    ax.axhline(0, color="0.6", lw=0.5, zorder=1)
    span = max(abs(hi - bias), 1e-12)
    ax.set_ylim(min(diff.min(), lo) - 0.35 * span, max(diff.max(), hi) + 0.35 * span)
    if annotate:
        unit = "%" if percent else ""
        fmt = f"{{:.{decimals}f}}{unit}"
        trans = ax.get_yaxis_transform()
        for y, text in ((hi, "+1.96 SD"), (bias, "Mean"), (lo, "−1.96 SD")):
            ax.text(0.99, y, f"{text} {fmt.format(y)}".replace("-", "−"), transform=trans,
                    ha="right", va="bottom", fontsize=small_pt())
    ax.set_xlabel("Mean of the two methods")
    ax.set_ylabel("Difference (%)" if percent else "Difference")
    return {"n": n, "bias": bias, "sd": sd, "lower": lo, "upper": hi}
