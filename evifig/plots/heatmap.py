import numpy as np

from ._common import text_color_on, small_pt


def heatmap_plot(ax, matrix, row_labels=None, col_labels=None,
                 cmap="viridis", vmin=None, vmax=None, colorbar=True, *,
                 annotate=False, fmt="{:.2f}", mask=None, colorbar_label=None):
    """Matrix as coloured cells.

    ``annotate=True`` writes each value in its cell, in black or white depending on the
    cell colour. ``mask`` is a boolean array of cells to leave blank, for example the upper
    triangle of a correlation matrix (``np.triu(np.ones_like(m, bool), k=1)``).
    """
    arr = np.asarray(matrix, dtype=float)
    shown = np.ma.masked_array(arr, mask=mask) if mask is not None else arr
    im = ax.imshow(shown, aspect="auto", cmap=cmap, vmin=vmin, vmax=vmax,
                   interpolation="nearest")
    if row_labels is not None:
        ax.set_yticks(range(len(row_labels)), row_labels)
    if col_labels is not None:
        ax.set_xticks(range(len(col_labels)), col_labels, rotation=45, ha="right")
    if annotate:
        for (i, j), v in np.ndenumerate(arr):
            if (mask is not None and np.asarray(mask)[i, j]) or not np.isfinite(v):
                continue
            ax.text(j, i, fmt.format(v).replace("-", "−"), ha="center", va="center",
                    fontsize=small_pt(), color=text_color_on(im.cmap(im.norm(v))))
    if colorbar:
        cb = ax.figure.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
        if colorbar_label:
            cb.set_label(colorbar_label)
    return ax
