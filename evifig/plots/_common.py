"""Helpers shared by the plot functions."""
import numpy as np

from ..styles.palettes import OKABE_ITO


def levels_of(groups, order=None):
    """Group labels as an array, and their levels in first-seen (or the given) order."""
    groups = np.asarray(groups)
    if order is not None:
        levels = list(order)
        missing = sorted(set(groups.tolist()) - set(levels), key=str)
        if missing:
            raise ValueError(f"groups not listed in order: {missing}")
        return groups, levels
    return groups, list(dict.fromkeys(groups.tolist()))


def palette(n, colors=None):
    """``n`` colours: the ones given, or Okabe-Ito, repeated if needed."""
    if isinstance(colors, str):
        return [colors] * n
    source = list(colors) if colors else OKABE_ITO
    return [source[i % len(source)] for i in range(n)]


def as_float(name, values):
    arr = np.asarray(values, dtype=float)
    if arr.ndim != 1:
        raise ValueError(f"{name} must be one-dimensional")
    return arr


def same_length(**arrays):
    lengths = {k: len(v) for k, v in arrays.items()}
    if len(set(lengths.values())) > 1:
        detail = ", ".join(f"{k}={n}" for k, n in lengths.items())
        raise ValueError(f"inputs must have the same length ({detail})")


def require_finite(**arrays):
    for name, arr in arrays.items():
        if not np.all(np.isfinite(arr)):
            raise ValueError(f"{name} must be finite")


def binary(name, values):
    arr = np.asarray(values)
    vals = set(np.unique(arr).tolist())
    if not vals <= {0, 1, True, False}:
        raise ValueError(f"{name} must hold only 0 and 1")
    return arr.astype(int)


def text_color_on(fill):
    """Black or white, whichever reads better on ``fill``."""
    from matplotlib.colors import to_rgb
    r, g, b = to_rgb(fill)
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    return "black" if lum > 0.55 else "white"


def small_pt():
    """Size for secondary text (values in cells, labels on points): the tick-label size.

    matplotlib's "small" is 0.833 of the body size, which puts a 6 pt body below a 5 pt
    glyph floor; the tick-label size set by ``apply_style`` never is.
    """
    import matplotlib as mpl
    tick = mpl.rcParams["xtick.labelsize"]
    try:
        return float(tick)
    except (TypeError, ValueError):
        return 0.9 * float(mpl.rcParams["font.size"])


def despine_y(ax):
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)


LABEL_OFFSETS_PT = [(3, 3), (3, -3), (-3, 3), (-3, -3), (5, 0), (-5, 0), (0, 6), (0, -6),
                    (7, 7), (-7, 7), (7, -7), (-7, -7), (10, 0), (-10, 0)]


def place_labels(ax, xs, ys, texts, *, fontsize=None, gap_pt=1.5, offsets=LABEL_OFFSETS_PT,
                 color="black"):
    """Label points without overlap, greedily, in the order given.

    Each label tries the offsets in turn and takes the first spot that stays inside the
    axes and keeps ``gap_pt`` clear of labels already placed and of other text in the
    axes. A label with no free spot is left out and returned in ``skipped``, so the
    caller can mention it rather than lose it silently. Place labels once the figure
    layout is final, because moving the axes afterwards changes the spacing.
    """
    from matplotlib.transforms import Bbox
    fig = ax.figure
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    pad = gap_pt * fig.dpi / 72.0
    axbox = ax.get_window_extent(renderer)
    taken = [t.get_window_extent(renderer) for t in ax.texts if t.get_visible() and t.get_text()]
    leg = ax.get_legend()
    if leg is not None:
        taken.append(leg.get_window_extent(renderer))
    placed, skipped = [], []
    for x, y, s in zip(xs, ys, texts):
        for dx, dy in offsets:
            ha = "left" if dx > 0 else ("right" if dx < 0 else "center")
            va = "bottom" if dy > 0 else ("top" if dy < 0 else "center")
            t = ax.annotate(str(s), (x, y), xytext=(dx, dy), textcoords="offset points", ha=ha,
                            va=va, fontsize=fontsize or small_pt(), color=color, zorder=6)
            bb = t.get_window_extent(renderer)
            grown = Bbox.from_extents(bb.x0 - pad, bb.y0 - pad, bb.x1 + pad, bb.y1 + pad)
            inside = (axbox.x0 <= bb.x0 and bb.x1 <= axbox.x1 and axbox.y0 <= bb.y0
                      and bb.y1 <= axbox.y1)
            if inside and not any(grown.overlaps(o) for o in taken):
                taken.append(bb)
                placed.append(t)
                break
            t.remove()
        else:
            skipped.append(str(s))
    return placed, skipped
