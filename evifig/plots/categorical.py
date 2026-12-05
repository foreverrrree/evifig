"""Counts and proportions: grouped bars and 100% stacked bars.

Bars start at zero and stand for an amount (a count, a percentage, a rate). For a
continuous outcome measured on each participant use ``mean_error_plot`` or
``violin_plot`` instead.
"""
import math

import numpy as np

from ._common import as_float, levels_of, palette, same_length, text_color_on, small_pt


def grouped_bar_plot(ax, categories, groups, values, *, lower=None, upper=None, colors=None,
                     category_order=None, group_order=None, width=0.8, value_labels=False,
                     fmt="{:.0f}", legend=True, horizontal=False):
    """Side-by-side bars: one cluster per category, one bar per group.

    Inputs are long format, one row per (category, group). ``lower`` and ``upper`` add
    interval whiskers (for example a 95% CI of a proportion) and must come from the
    analysis; nothing is computed here.
    """
    values = as_float("values", values)
    categories, cats = levels_of(categories, category_order)
    groups, grps = levels_of(groups, group_order)
    same_length(categories=categories, groups=groups, values=values)
    if np.any(values < 0):
        raise ValueError("bar heights must be non-negative; use a dot plot for signed values")
    seen = set()
    for c, g in zip(categories.tolist(), groups.tolist()):
        if (c, g) in seen:
            raise ValueError(f"more than one value for category {c!r}, group {g!r}")
        seen.add((c, g))
    lo = as_float("lower", lower) if lower is not None else None
    hi = as_float("upper", upper) if upper is not None else None
    cols = palette(len(grps), colors)
    step = width / len(grps)
    bar = ax.barh if horizontal else ax.bar
    for j, (g, col) in enumerate(zip(grps, cols)):
        pos, h, err = [], [], [[], []]
        for i, c in enumerate(cats):
            m = (categories == c) & (groups == g)
            if not m.any():
                continue
            k = int(np.flatnonzero(m)[0])
            pos.append(i - width / 2 + step * (j + 0.5))
            h.append(values[k])
            if lo is not None and hi is not None:
                err[0].append(values[k] - lo[k])
                err[1].append(hi[k] - values[k])
        kw = {"color": col, "label": str(g), "zorder": 2}
        bars = bar(pos, h, step * 0.92, **kw)
        if err[0]:
            ex, ey = (h, pos) if horizontal else (pos, h)
            ax.errorbar(ex, ey, **({"xerr": err} if horizontal else {"yerr": err}), fmt="none",
                        ecolor="black", elinewidth=0.6, capsize=1.5, capthick=0.6, zorder=3)
        if value_labels:
            ax.bar_label(bars, labels=[fmt.format(v) for v in h], padding=1.2,
                         fontsize=small_pt())
    ticks = (ax.set_yticks if horizontal else ax.set_xticks)
    ticks(range(len(cats)), [str(c) for c in cats])
    if horizontal:
        ax.invert_yaxis()
    if legend and len(grps) > 1:
        ax.legend(frameon=False)
    return ax


def stacked_bar_plot(ax, categories, segments, values, *, percent=True, colors=None,
                     category_order=None, segment_order=None, horizontal=True,
                     show_values=True, min_label=7.0, fmt=None, legend=True,
                     legend_cols=None, width=0.7):
    """100% stacked bars (or stacked counts with ``percent=False``).

    Suited to ordered responses (Likert items, severity grades, best response). Each
    segment shows its share when it is at least ``min_label`` percent wide, rounded half up
    unless ``fmt`` is given (Python's own rounding sends 62.5 to 62 but 37.5 to 38). Returns the
    table of shares as ``{category: {segment: share}}``.
    """
    values = as_float("values", values)
    categories, cats = levels_of(categories, category_order)
    segments, segs = levels_of(segments, segment_order)
    same_length(categories=categories, segments=segments, values=values)
    if np.any(values < 0):
        raise ValueError("stacked values must be non-negative")
    table = np.zeros((len(cats), len(segs)))
    for c, s, v in zip(categories.tolist(), segments.tolist(), values):
        table[cats.index(c), segs.index(s)] += v
    totals = table.sum(axis=1, keepdims=True)
    shown = np.divide(table * 100.0, totals, out=np.zeros_like(table), where=totals > 0) \
        if percent else table
    cols = palette(len(segs), colors)
    left = np.zeros(len(cats))
    pos = np.arange(len(cats))
    for j, (s, col) in enumerate(zip(segs, cols)):
        w = shown[:, j]
        if horizontal:
            ax.barh(pos, w, width, left=left, color=col, label=str(s), edgecolor="white",
                    linewidth=0.5)
        else:
            ax.bar(pos, w, width, bottom=left, color=col, label=str(s), edgecolor="white",
                   linewidth=0.5)
        if show_values:
            share = shown[:, j] if percent else np.divide(
                table[:, j] * 100, totals[:, 0], out=np.zeros(len(cats)), where=totals[:, 0] > 0)
            for i in range(len(cats)):
                if share[i] >= min_label:
                    xy = (left[i] + w[i] / 2, pos[i]) if horizontal else (pos[i], left[i] + w[i] / 2)
                    label = fmt.format(w[i]) if fmt else str(int(math.floor(w[i] + 0.5)))
                    ax.text(*xy, label, ha="center", va="center",
                            color=text_color_on(col), fontsize=small_pt())
        left += w
    if horizontal:
        ax.set_yticks(pos, [str(c) for c in cats])
        ax.invert_yaxis()
        if percent:
            ax.set_xlim(0, 100)
    else:
        ax.set_xticks(pos, [str(c) for c in cats])
        if percent:
            ax.set_ylim(0, 100)
    if legend:
        ax.legend(loc="lower left", bbox_to_anchor=(0, 1.01), ncol=legend_cols or len(segs),
                  frameon=False, handlelength=1.0, handletextpad=0.4, columnspacing=0.9,
                  borderaxespad=0)
    return {c: {s: float(shown[i, j]) for j, s in enumerate(segs)} for i, c in enumerate(cats)}
