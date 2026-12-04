import numpy as np

def longitudinal_plot(ax, times, estimates, lower=None, upper=None,
                      label=None, color=None, marker="o"):
    x = np.asarray(times)
    y = np.asarray(estimates, dtype=float)
    ax.plot(x, y, marker=marker, label=label, color=color)
    if lower is not None and upper is not None:
        ax.fill_between(x, lower, upper, alpha=0.18, color=color, linewidth=0)
    return ax
