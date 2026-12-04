import numpy as np

def distribution_plot(ax, groups, values, colors=None, show_points=True,
                      show_box=True, jitter=0.08, seed=0):
    groups = np.asarray(groups)
    values = np.asarray(values, dtype=float)
    levels = list(dict.fromkeys(groups.tolist()))
    rng = np.random.default_rng(seed)
    data = [values[groups == lvl] for lvl in levels]
    if show_box:
        ax.boxplot(data, positions=np.arange(len(levels)), widths=0.5,
                   patch_artist=False, showfliers=False)
    if show_points:
        for i, arr in enumerate(data):
            x = rng.normal(i, jitter, size=len(arr))
            c = colors[i] if colors else "0.25"
            ax.scatter(x, arr, s=9, alpha=0.75, color=c, linewidths=0)
    ax.set_xticks(range(len(levels)), levels)
    return ax
