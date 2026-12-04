import numpy as np

def _km(times, events):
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

def kaplan_meier_plot(ax, times, events, groups=None, colors=None):
    times = np.asarray(times)
    events = np.asarray(events)
    if groups is None:
        x, y = _km(times, events)
        ax.step(x, y, where="post")
    else:
        groups = np.asarray(groups)
        levels = list(dict.fromkeys(groups.tolist()))
        for i, level in enumerate(levels):
            mask = groups == level
            x, y = _km(times[mask], events[mask])
            c = colors[i] if colors else None
            ax.step(x, y, where="post", label=str(level), color=c)
        ax.legend(frameon=False)
    ax.set_ylim(0, 1.02)
    ax.set_ylabel("Survival probability")
    ax.set_xlabel("Time")
    return ax
