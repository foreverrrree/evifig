"""Per-patient response plots used in oncology trials."""
import numpy as np

from ._common import as_float, levels_of, palette, require_finite, same_length

RECIST_COLORS = {"CR": "#0072B2", "PR": "#56B4E9", "SD": "#999999", "PD": "#D55E00",
                 "NE": "#E0E0E0"}
EVENT_MARKERS = ["o", "^", "s", "D", "v", "P", "X"]


def waterfall_plot(ax, values, categories=None, *, colors=None, order=None,
                   thresholds=(20.0, -30.0), ylabel="Best change from baseline (%)",
                   legend=True, width=0.8):
    """One bar per patient, sorted from largest increase to largest decrease.

    ``values`` is usually the best percentage change in the sum of target lesions.
    ``thresholds`` draws the RECIST 1.1 lines (+20% progression, -30% partial response);
    pass ``()`` to leave them out. ``categories`` (for example best overall response)
    colours the bars. Bars are not clipped: values above 100% are drawn as they are.
    """
    values = as_float("values", values)
    require_finite(values=values)
    idx = np.argsort(-values, kind="mergesort")
    v = values[idx]
    x = np.arange(len(v))
    if categories is None:
        ax.bar(x, v, width, color=palette(1, colors)[0], linewidth=0)
    else:
        cats, levels = levels_of(categories, order)
        same_length(values=values, categories=cats)
        cats = cats[idx]
        if colors is None and set(levels) <= set(RECIST_COLORS):
            cmap = {lvl: RECIST_COLORS[lvl] for lvl in levels}
        elif isinstance(colors, dict):
            cmap = colors
        else:
            cmap = dict(zip(levels, palette(len(levels), colors)))
        for lvl in levels:
            m = cats == lvl
            ax.bar(x[m], v[m], width, color=cmap[lvl], label=str(lvl), linewidth=0)
        if legend:
            ax.legend(frameon=False, ncol=len(levels), loc="upper right",
                      handlelength=1.0, columnspacing=0.8)
    for t in thresholds:
        ax.axhline(t, color="0.35", lw=0.6, ls="--", zorder=0)
    ax.axhline(0, color="black", lw=0.6)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.set_xlim(-0.8, len(v) - 0.2)
    ax.set_ylabel(ylabel)
    ax.set_xlabel("Patients")
    return idx


def swimmer_plot(ax, subjects, durations, *, groups=None, events=None, ongoing=None,
                 colors=None, order=None, marker_colors=None, height=0.6, legend=True,
                 sort=True):
    """Horizontal bar per patient for time on study, with events marked along it.

    ``events`` maps an event name to ``(subjects, times)``, for example
    ``{"Response": (ids, months), "Progression": (ids, months)}``. ``ongoing`` is a
    boolean per patient; an arrow at the end of the bar means follow-up continues.
    Returns the subjects in the order drawn, top to bottom.
    """
    subjects = np.asarray(subjects)
    durations = as_float("durations", durations)
    same_length(subjects=subjects, durations=durations)
    require_finite(durations=durations)
    if len(set(subjects.tolist())) != len(subjects):
        raise ValueError("each subject must appear once")
    idx = np.argsort(-durations, kind="mergesort") if sort else np.arange(len(subjects))
    row = {s: i for i, s in enumerate(subjects[idx].tolist())}
    if groups is not None:
        g, levels = levels_of(groups, order)
        same_length(subjects=subjects, groups=g)
        cmap = dict(zip(levels, palette(len(levels), colors)))
        for lvl in levels:
            m = g[idx] == lvl
            ax.barh(np.flatnonzero(m), durations[idx][m], height, color=cmap[lvl],
                    label=str(lvl), linewidth=0, zorder=1)
    else:
        ax.barh(np.arange(len(idx)), durations[idx], height, color=palette(1, colors)[0],
                linewidth=0, zorder=1)
    span = float(durations.max()) if len(durations) else 1.0
    if ongoing is not None:
        ongoing = np.asarray(ongoing, dtype=bool)
        same_length(subjects=subjects, ongoing=ongoing)
        for k in np.flatnonzero(ongoing[idx]):
            end = durations[idx][k]
            ax.annotate("", xy=(end + 0.06 * span, k), xytext=(end + 0.005 * span, k),
                        arrowprops={"arrowstyle": "-|>", "lw": 0.6, "color": "black",
                                    "mutation_scale": 5}, zorder=3)
    if events:
        mcols = palette(len(events), marker_colors or ["black", "#D55E00", "#009E73",
                                                       "#CC79A7", "#E69F00"])
        for (name, (ev_subj, ev_t)), mk, mc in zip(events.items(), EVENT_MARKERS, mcols):
            ev_t = as_float(f"{name} times", ev_t)
            ev_subj = np.asarray(ev_subj)
            same_length(subjects=ev_subj, times=ev_t)
            unknown = sorted(set(ev_subj.tolist()) - set(row), key=str)
            if unknown:
                raise ValueError(f"{name}: unknown subjects {unknown}")
            ax.scatter(ev_t, [row[s] for s in ev_subj.tolist()], marker=mk, s=14,
                       color=mc, edgecolors="white", linewidths=0.4, zorder=4, label=name)
    ax.set_yticks(range(len(idx)), [str(s) for s in subjects[idx]])
    ax.set_ylim(len(idx) - 0.5, -0.5)
    ax.set_xlim(0, span * 1.1)
    ax.tick_params(axis="y", length=0)
    if legend and (groups is not None or events):
        ax.legend(frameon=False, loc="lower right")
    return subjects[idx].tolist()
