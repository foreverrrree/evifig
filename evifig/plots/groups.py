"""Continuous outcomes by group: means with intervals, paired values, violins,
histograms and individual trajectories.

Every function draws the observations themselves (or their full distribution) next to
any summary, so a reader can see the sample behind a mean.
"""
import numpy as np

from ._common import as_float, levels_of, palette, require_finite, same_length
from ._stats import mean_interval

ERROR_LABELS = {"ci95": "mean and 95% CI", "sd": "mean and SD", "sem": "mean and SEM"}


def mean_error_plot(ax, groups, values, *, error="ci95", colors=None, order=None,
                    show_points=True, jitter=0.08, seed=0, point_size=8, offset=0.22):
    """Each observation as a dot, with the group mean and its interval beside it.

    ``error`` is ``"ci95"`` (t-based 95% confidence interval), ``"sd"`` or ``"sem"``;
    say which one in the legend. Returns ``{group: (n, mean, lower, upper)}``.
    A dot plot is used instead of a bar chart because bars hide the distribution of
    continuous data.
    """
    values = as_float("values", values)
    groups, levels = levels_of(groups, order)
    same_length(groups=groups, values=values)
    cols = palette(len(levels), colors)
    rng = np.random.default_rng(seed)
    summary = {}
    for i, (lvl, c) in enumerate(zip(levels, cols)):
        v = values[groups == lvl]
        v = v[np.isfinite(v)]
        n, m, lo, hi = mean_interval(v, error)
        summary[lvl] = (n, m, lo, hi)
        if show_points and n:
            x = i - offset / 2 + rng.uniform(-jitter, jitter, n)
            ax.scatter(x, v, s=point_size, color=c, alpha=0.55, linewidths=0, zorder=2)
        xm = i + offset / 2 if show_points else i
        if np.isfinite(lo):
            ax.errorbar(xm, m, yerr=[[m - lo], [hi - m]], fmt="none", ecolor="black",
                        elinewidth=0.8, capsize=2.2, capthick=0.8, zorder=3)
        ax.scatter([xm], [m], s=18, color="black", zorder=4, linewidths=0)
    ax.set_xticks(range(len(levels)), [str(x) for x in levels])
    ax.set_xlim(-0.6, len(levels) - 0.4)
    return summary


def paired_plot(ax, before, after, *, labels=("Before", "After"), color=None,
                line_color="0.65", show_mean=True, error="ci95"):
    """One line per participant joining two measurements, with the mean at each time.

    Pairs with a missing value are dropped and counted in the return value
    ``{"n_pairs", "n_dropped", "mean_before", "mean_after", "mean_change"}``.
    """
    before = as_float("before", before)
    after = as_float("after", after)
    same_length(before=before, after=after)
    keep = np.isfinite(before) & np.isfinite(after)
    b, a = before[keep], after[keep]
    color = color or "#0072B2"
    for y0, y1 in zip(b, a):
        ax.plot([0, 1], [y0, y1], color=line_color, lw=0.5, alpha=0.8, zorder=1)
    ax.scatter(np.zeros(len(b)), b, s=7, color=line_color, linewidths=0, zorder=2)
    ax.scatter(np.ones(len(a)), a, s=7, color=line_color, linewidths=0, zorder=2)
    if show_mean and len(b):
        for x, v in ((0, b), (1, a)):
            n, m, lo, hi = mean_interval(v, error)
            if np.isfinite(lo):
                ax.errorbar(x, m, yerr=[[m - lo], [hi - m]], fmt="none", ecolor=color,
                            elinewidth=1.0, capsize=2.5, capthick=1.0, zorder=4)
        ax.plot([0, 1], [b.mean(), a.mean()], color=color, lw=1.4, marker="o", ms=3.5, zorder=5)
    ax.set_xticks([0, 1], list(labels))
    ax.set_xlim(-0.35, 1.35)
    return {"n_pairs": int(keep.sum()), "n_dropped": int((~keep).sum()),
            "mean_before": float(b.mean()) if len(b) else np.nan,
            "mean_after": float(a.mean()) if len(a) else np.nan,
            "mean_change": float((a - b).mean()) if len(b) else np.nan}


def violin_plot(ax, groups, values, *, colors=None, order=None, show_box=True,
                show_points=False, jitter=0.06, seed=0, width=0.75, bw_method=None):
    """Kernel density outline per group, with the median and quartiles inside.

    Groups with fewer than two finite values are drawn as points only.
    """
    values = as_float("values", values)
    groups, levels = levels_of(groups, order)
    same_length(groups=groups, values=values)
    cols = palette(len(levels), colors)
    data = [values[(groups == lvl) & np.isfinite(values)] for lvl in levels]
    drawable = [i for i, d in enumerate(data) if len(d) >= 2 and np.ptp(d) > 0]
    if drawable:
        parts = ax.violinplot([data[i] for i in drawable], positions=drawable, widths=width,
                              showextrema=False, bw_method=bw_method)
        for body, i in zip(parts["bodies"], drawable):
            body.set_facecolor(cols[i])
            body.set_edgecolor(cols[i])
            body.set_alpha(0.35)
            body.set_linewidth(0.6)
    rng = np.random.default_rng(seed)
    for i, d in enumerate(data):
        if not len(d):
            continue
        if show_points or i not in drawable:
            ax.scatter(i + rng.uniform(-jitter, jitter, len(d)), d, s=5, color=cols[i],
                       alpha=0.6, linewidths=0, zorder=2)
        if show_box:
            q1, med, q3 = np.percentile(d, [25, 50, 75])
            ax.plot([i, i], [q1, q3], color="black", lw=2.2, solid_capstyle="butt", zorder=3)
            ax.scatter([i], [med], s=10, color="white", edgecolors="black", linewidths=0.5,
                       zorder=4)
    ax.set_xticks(range(len(levels)), [str(x) for x in levels])
    ax.set_xlim(-0.6, len(levels) - 0.4)
    return ax


def histogram_plot(ax, values, *, groups=None, bins="auto", density=False, colors=None,
                   order=None, alpha=0.45, legend=True):
    """Histogram; with ``groups``, overlaid histograms on shared bin edges.

    Returns the bin edges, so other panels can reuse them.
    """
    values = as_float("values", values)
    finite = values[np.isfinite(values)]
    edges = np.histogram_bin_edges(finite, bins=bins)
    if groups is None:
        c = palette(1, colors)[0]
        ax.hist(finite, bins=edges, density=density, color=c, alpha=alpha + 0.2,
                edgecolor="white", linewidth=0.4)
    else:
        groups, levels = levels_of(groups, order)
        same_length(groups=groups, values=values)
        cols = palette(len(levels), colors)
        for lvl, c in zip(levels, cols):
            v = values[(groups == lvl) & np.isfinite(values)]
            ax.hist(v, bins=edges, density=density, color=c, alpha=alpha, label=str(lvl),
                    edgecolor="none")
            ax.hist(v, bins=edges, density=density, histtype="step", color=c, linewidth=0.7)
        if legend:
            ax.legend(frameon=False)
    ax.set_ylabel("Density" if density else "Count")
    return edges


def spaghetti_plot(ax, subjects, times, values, *, groups=None, colors=None, order=None,
                   show_mean=True, alpha=0.25, legend=True):
    """One thin line per participant over time, with the group mean at each time point.

    The mean at a time point uses every participant measured then, so it can move
    because of who dropped out; say so in the legend when follow-up is incomplete.
    """
    subjects = np.asarray(subjects)
    times = as_float("times", times)
    values = as_float("values", values)
    same_length(subjects=subjects, times=times, values=values)
    require_finite(times=times)
    if groups is None:
        groups_arr, levels = np.zeros(len(subjects), dtype=int), [None]
    else:
        groups_arr, levels = levels_of(groups, order)
        same_length(subjects=subjects, groups=groups_arr)
    cols = palette(len(levels), colors)
    for lvl, c in zip(levels, cols):
        in_group = groups_arr == lvl if lvl is not None else np.ones(len(subjects), bool)
        for s in dict.fromkeys(subjects[in_group].tolist()):
            m = in_group & (subjects == s) & np.isfinite(values)
            o = np.argsort(times[m])
            ax.plot(times[m][o], values[m][o], color=c, lw=0.5, alpha=alpha, zorder=1)
        if show_mean:
            ut = np.unique(times[in_group])
            means = [np.nanmean(values[in_group & (times == t)]) for t in ut]
            ax.plot(ut, means, color=c, lw=1.6, marker="o", ms=3.2, zorder=3,
                    label=str(lvl) if lvl is not None else None)
    if legend and groups is not None:
        ax.legend(frameon=False)
    return ax
