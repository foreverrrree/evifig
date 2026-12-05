def label_panels(axes, labels=None, x=-0.12, y=1.08, fontsize=8):
    axes = list(axes)
    if labels is None:
        labels = [chr(ord("a") + i) for i in range(len(axes))]
    for ax, label in zip(axes, labels):
        ax.text(x, y, label, transform=ax.transAxes, fontweight="bold",
                fontsize=fontsize, va="top", ha="left")
    return axes
