"""Plots for diagnostic and prediction models: precision-recall, calibration and
decision curves. ``roc_plot`` lives in ``evifig.plots.roc``.
"""
import numpy as np

from ._common import as_float, binary, palette, same_length
from ._stats import wilson_interval


def _models(y_score, label):
    if isinstance(y_score, dict):
        return list(y_score.items())
    return [(label, y_score)]


def pr_curve(y_true, y_score):
    """Precision and recall at every distinct threshold, and average precision.

    Average precision is the step-wise area, sum over thresholds of
    (R_n - R_{n-1}) * P_n, the same definition as scikit-learn.
    """
    y = binary("y_true", y_true)
    s = as_float("y_score", y_score)
    same_length(y_true=y, y_score=s)
    if y.sum() == 0:
        raise ValueError("precision-recall needs at least one positive case")
    order = np.argsort(-s, kind="mergesort")
    s, y = s[order], y[order]
    last = np.r_[np.flatnonzero(np.diff(s) != 0), len(s) - 1]  # end of each tie block
    tp = np.cumsum(y)[last]
    fp = (last + 1) - tp
    precision = tp / (tp + fp)
    recall = tp / y.sum()
    ap = float(np.sum(np.diff(np.r_[0.0, recall]) * precision))
    return np.r_[1.0, precision], np.r_[0.0, recall], ap


def pr_curve_plot(ax, y_true, y_score, *, colors=None, label=None, baseline=True, legend=True):
    """Precision-recall curve(s), with the prevalence as the no-skill line.

    ``y_score`` may be a dict ``{name: scores}`` to compare models on the same cases.
    Returns ``{name: average_precision}``.
    """
    y = binary("y_true", y_true)
    models = _models(y_score, label)
    cols = palette(len(models), colors)
    out = {}
    for (name, s), c in zip(models, cols):
        precision, recall, ap = pr_curve(y, s)
        out[name] = ap
        shown = f"{name} (AP = {ap:.3f})" if name else f"AP = {ap:.3f}"
        # precision P_n holds over (R_{n-1}, R_n], a "pre" step when recall increases
        ax.step(recall, precision, where="pre", color=c, label=shown)
    if baseline:
        ax.axhline(y.mean(), color="0.55", lw=0.6, ls="--")
    ax.set(xlim=(0, 1), ylim=(0, 1.02), xlabel="Recall (sensitivity)",
           ylabel="Precision (PPV)")
    if legend:
        ax.legend(frameon=False, loc="lower left")
    return out


def calibration_table(y_true, y_prob, bins=10, strategy="quantile"):
    """Observed proportion against mean predicted risk in ``bins`` groups.

    ``strategy`` is ``"quantile"`` (equal numbers per group) or ``"uniform"`` (equal-width
    risk bands). Each row is ``(n, mean_predicted, observed, lower, upper)``, with a Wilson
    95% interval for the observed proportion.
    """
    y = binary("y_true", y_true)
    p = as_float("y_prob", y_prob)
    same_length(y_true=y, y_prob=p)
    if np.any(~np.isfinite(p)) or np.any(p < 0) or np.any(p > 1):
        raise ValueError("predicted probabilities must lie in [0, 1]")
    if strategy == "quantile":
        order = np.argsort(p, kind="mergesort")
        groups = np.array_split(order, bins)
    elif strategy == "uniform":
        edges = np.linspace(0, 1, bins + 1)
        which = np.clip(np.searchsorted(edges, p, side="right") - 1, 0, bins - 1)
        groups = [np.flatnonzero(which == b) for b in range(bins)]
    else:
        raise ValueError("strategy must be 'quantile' or 'uniform'")
    rows = []
    for g in groups:
        if len(g) == 0:
            continue
        k, n = int(y[g].sum()), len(g)
        lo, hi = wilson_interval(k, n)
        rows.append((n, float(p[g].mean()), k / n, lo, hi))
    return rows


def calibration_plot(ax, y_true, y_prob, *, bins=10, strategy="quantile", color=None,
                     show_hist=True, hist_bins=40, annotate=True):
    """Observed against predicted risk, grouped, with the line of perfect calibration.

    A strip along the bottom shows how the predicted risks are spread. Returns
    ``{"bins": rows, "brier": score, "mean_predicted", "observed"}``; the Brier score is
    the mean squared difference between prediction and outcome.
    """
    y = binary("y_true", y_true)
    p = as_float("y_prob", y_prob)
    rows = calibration_table(y, p, bins, strategy)
    color = color or "#0072B2"
    ax.plot([0, 1], [0, 1], color="0.55", lw=0.6, ls="--", zorder=1)
    mp = np.array([r[1] for r in rows])
    ob = np.array([r[2] for r in rows])
    lo = np.array([r[3] for r in rows])
    hi = np.array([r[4] for r in rows])
    ax.errorbar(mp, ob, yerr=[ob - lo, hi - ob], fmt="o-", color=color, ms=3, lw=0.8,
                elinewidth=0.6, capsize=1.5, zorder=3)
    if show_hist:
        counts, edges = np.histogram(p, bins=hist_bins, range=(0, 1))
        h = 0.08 * counts / max(counts.max(), 1)
        ax.bar(edges[:-1], h, width=np.diff(edges), align="edge", color="0.6",
               linewidth=0, zorder=2)
    brier = float(np.mean((p - y) ** 2))
    if annotate:
        ax.text(0.03, 0.97, f"Brier score {brier:.3f}\nn = {len(y)}", transform=ax.transAxes,
                ha="left", va="top")
    ax.set(xlim=(0, 1), ylim=(0, 1), xlabel="Predicted risk", ylabel="Observed proportion")
    ax.set_aspect("equal", adjustable="box")
    return {"bins": rows, "brier": brier, "mean_predicted": float(p.mean()),
            "observed": float(y.mean())}


def net_benefit(y_true, y_prob, thresholds):
    """Net benefit of treating patients whose predicted risk is at or above each threshold.

    NB = TP/n - FP/n * pt / (1 - pt) (Vickers and Elkin 2006).
    """
    y = binary("y_true", y_true)
    p = as_float("y_prob", y_prob)
    same_length(y_true=y, y_prob=p)
    n = len(y)
    out = []
    for pt in thresholds:
        treat = p >= pt
        tp = np.sum(treat & (y == 1))
        fp = np.sum(treat & (y == 0))
        out.append(tp / n - fp / n * pt / (1 - pt))
    return np.asarray(out)


def decision_curve_plot(ax, y_true, y_prob, *, thresholds=None, colors=None, label="Model",
                        legend=True, ymin=-0.05):
    """Decision curve: net benefit across threshold probabilities, against treating
    everyone and treating no one.

    ``y_prob`` may be a dict ``{name: risks}``. ``thresholds`` defaults to 0.01 to 0.60.
    Returns ``{"thresholds", "treat_all", name: net_benefit, ...}``.
    """
    y = binary("y_true", y_true)
    th = np.asarray(thresholds if thresholds is not None else np.linspace(0.01, 0.60, 60),
                    dtype=float)
    if np.any(th <= 0) or np.any(th >= 1):
        raise ValueError("thresholds must lie strictly between 0 and 1")
    prev = y.mean()
    treat_all = prev - (1 - prev) * th / (1 - th)
    out = {"thresholds": th, "treat_all": treat_all}
    models = _models(y_prob, label)
    cols = palette(len(models), colors)
    for (name, p), c in zip(models, cols):
        nb = net_benefit(y, p, th)
        out[name] = nb
        ax.plot(th, nb, color=c, label=name)
    ax.plot(th, treat_all, color="0.45", lw=0.7, label="Treat all")
    ax.axhline(0, color="black", lw=0.7, label="Treat none")
    top = max(prev, max(float(np.max(v)) for k, v in out.items() if k not in ("thresholds",)))
    ax.set_ylim(ymin, top * 1.12 + 0.005)
    ax.set_xlim(th.min(), th.max())
    ax.set_xlabel("Threshold probability")
    ax.set_ylabel("Net benefit")
    if legend:
        ax.legend(frameon=False, loc="upper right")
    return out
