"""Time-to-event plots: Kaplan-Meier curves, numbers at risk and cumulative incidence."""
import math

import numpy as np

from ._common import levels_of, palette, same_length
from ._stats import Z975


def _km(times, events):
    """Kaplan-Meier step coordinates (x, y) starting at (0, 1)."""
    times = np.asarray(times, dtype=float)
    events = np.asarray(events, dtype=int)
    event_times = np.sort(np.unique(times[events == 1]))
    surv = 1.0
    xs, ys = [0.0], [1.0]
    for t in event_times:
        at_risk = np.sum(times >= t)
        d = np.sum((times == t) & (events == 1))
        xs += [t, t]
        ys += [surv, surv * (1 - d / at_risk)]
        surv = ys[-1]
    if len(times):
        xs.append(float(times.max()))
        ys.append(surv)
    return np.asarray(xs), np.asarray(ys)


def km_table(times, events):
    """Kaplan-Meier estimate at each distinct event time.

    Returns arrays ``time, n_risk, n_event, surv, lower, upper``. The 95% interval uses
    Greenwood's variance on the log(-log) scale, which keeps it inside 0 to 1.
    """
    times = np.asarray(times, dtype=float)
    events = np.asarray(events, dtype=int)
    ut = np.sort(np.unique(times[events == 1]))
    n_risk = np.array([np.sum(times >= t) for t in ut])
    n_event = np.array([np.sum((times == t) & (events == 1)) for t in ut])
    surv = np.cumprod(1.0 - n_event / n_risk)
    with np.errstate(divide="ignore", invalid="ignore"):
        green = np.cumsum(n_event / (n_risk * (n_risk - n_event)))
        se_loglog = np.sqrt(green) / np.abs(np.log(surv))
        lower = surv ** np.exp(Z975 * se_loglog)
        upper = surv ** np.exp(-Z975 * se_loglog)
    done = surv <= 0
    lower[done], upper[done] = 0.0, 0.0
    return ut, n_risk, n_event, surv, lower, upper


def _steps(t, y, t_end):
    x = np.r_[0.0, t, t_end] if t_end > (t[-1] if len(t) else 0) else np.r_[0.0, t]
    v = np.r_[1.0, y, y[-1] if len(y) else 1.0][: len(x)]
    return x, v


def kaplan_meier_plot(ax, times, events, groups=None, colors=None, *, order=None, ci=False,
                      censor_marks=False, ci_alpha=0.15, legend=True):
    """Kaplan-Meier curves, one per group.

    ``ci=True`` shades the pointwise 95% confidence band (Greenwood, log-log) and
    ``censor_marks=True`` puts a small vertical tick where a participant was censored.
    """
    times = np.asarray(times, dtype=float)
    events = np.asarray(events, dtype=int)
    same_length(times=times, events=events)
    if groups is None:
        sets = [(None, np.ones(len(times), bool))]
    else:
        groups, levels = levels_of(groups, order)
        same_length(times=times, groups=groups)
        sets = [(lvl, groups == lvl) for lvl in levels]
    cols = palette(len(sets), colors) if (colors or groups is not None) else [None]
    for (lvl, mask), c in zip(sets, cols):
        t, e = times[mask], events[mask]
        x, y = _km(t, e)
        line, = ax.step(x, y, where="post", color=c, label=None if lvl is None else str(lvl))
        c = line.get_color()
        if ci:
            ut, _, _, _, lo, hi = km_table(t, e)
            if len(ut):
                xs, lo_s = _steps(ut, lo, t.max())
                _, hi_s = _steps(ut, hi, t.max())
                ax.fill_between(xs, lo_s, hi_s, step="post", color=c, alpha=ci_alpha,
                                linewidth=0)
        if censor_marks:
            ct = t[e == 0]
            if len(ct):
                # survival just after each censoring time (the step's right-hand value)
                sx = np.array([y[np.searchsorted(x, v, side="right") - 1] for v in ct])
                ax.scatter(ct, sx, marker="|", s=12, color=c, linewidths=0.6, zorder=3)
    if legend and groups is not None:
        ax.legend(frameon=False)
    ax.set_ylim(0, 1.02)
    ax.set_ylabel("Survival probability")
    ax.set_xlabel("Time")
    return ax


def number_at_risk(times, at):
    times = np.asarray(times, dtype=float)
    return [int(np.sum(times >= t)) for t in at]


def number_at_risk_table(ax, times, groups=None, *, at=None, order=None, colors=None,
                         title="Number at risk", color_labels=True):
    """Numbers still at risk under a Kaplan-Meier plot.

    Put it in its own axes below the curves with ``sharex`` so the columns line up with
    the time ticks; ``at`` defaults to those ticks. Returns ``{group: [n at each time]}``.
    """
    times = np.asarray(times, dtype=float)
    if groups is None:
        sets = [("All", np.ones(len(times), bool))]
    else:
        groups, levels = levels_of(groups, order)
        same_length(times=times, groups=groups)
        sets = [(lvl, groups == lvl) for lvl in levels]
    if at is None:
        lo, hi = ax.get_xlim()
        at = [t for t in ax.get_xticks() if lo - 1e-9 <= t <= hi + 1e-9]
    cols = palette(len(sets), colors)
    rows = {}
    for row, ((lvl, mask), c) in enumerate(zip(sets, cols)):
        counts = number_at_risk(times[mask], at)
        rows[lvl] = counts
        for t, n in zip(at, counts):
            ax.text(t, row, str(n), ha="center", va="center", color=c if color_labels else None)
    ax.set_ylim(len(sets) - 0.5, -0.5)
    ax.set_yticks(range(len(sets)), [str(lvl) for lvl, _ in sets])
    if color_labels:
        for lab, c in zip(ax.get_yticklabels(), cols):
            lab.set_color(c)
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="both", length=0)
    ax.tick_params(axis="x", labelbottom=False)
    ax.set_xlabel("")
    if title:
        ax.set_title(title, loc="left", fontsize="medium", pad=2)
    return rows


def cumulative_incidence(times, events, cause=1):
    """Aalen-Johansen cumulative incidence of ``cause`` with competing events.

    ``events`` codes 0 for censored and 1, 2, ... for the event types. With a single event
    type this equals 1 - Kaplan-Meier. Returns step coordinates ``(x, y)``.
    """
    times = np.asarray(times, dtype=float)
    events = np.asarray(events, dtype=int)
    ut = np.sort(np.unique(times[events > 0]))
    surv, cif = 1.0, 0.0
    xs, ys = [0.0], [0.0]
    for t in ut:
        n = np.sum(times >= t)
        d_all = np.sum((times == t) & (events > 0))
        d_k = np.sum((times == t) & (events == cause))
        cif += surv * d_k / n
        surv *= 1.0 - d_all / n
        xs += [t, t]
        ys += [ys[-1], cif]
    if len(times):
        xs.append(float(times.max()))
        ys.append(cif)
    return np.asarray(xs), np.asarray(ys)


def cumulative_incidence_plot(ax, times, events, groups=None, *, cause=1, colors=None,
                              order=None, legend=True, ylabel="Cumulative incidence"):
    """Cumulative incidence curves that account for competing events.

    Use this instead of 1 - Kaplan-Meier when another event (often death) stops the event
    of interest from happening: 1 - KM then overstates the incidence.
    """
    times = np.asarray(times, dtype=float)
    events = np.asarray(events, dtype=int)
    same_length(times=times, events=events)
    if np.any(events < 0):
        raise ValueError("events must be 0 (censored) or a positive event code")
    if groups is None:
        sets = [(None, np.ones(len(times), bool))]
    else:
        groups, levels = levels_of(groups, order)
        same_length(times=times, groups=groups)
        sets = [(lvl, groups == lvl) for lvl in levels]
    cols = palette(len(sets), colors)
    top = 0.0
    for (lvl, mask), c in zip(sets, cols):
        x, y = cumulative_incidence(times[mask], events[mask], cause)
        ax.step(x, y, where="post", color=c, label=None if lvl is None else str(lvl))
        top = max(top, float(y.max()) if len(y) else 0.0)
    if legend and groups is not None:
        ax.legend(frameon=False)
    ax.set_ylim(0, min(1.0, max(0.05, math.ceil(top * 11) / 10)))
    ax.set_ylabel(ylabel)
    ax.set_xlabel("Time")
    return ax
