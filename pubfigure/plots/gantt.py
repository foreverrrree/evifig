"""Project timeline (Gantt) for grant and protocol figures.

Light alternating year bands instead of dark header blocks, task names as y labels,
bars on a half-period grid, and milestones as diamonds on their own row with labels
placed left of the marker. Bar text is white only when the bar colour is dark enough
for white to pass a 4.5:1 contrast check; otherwise it is dark.
"""
from matplotlib.colors import to_rgb
from matplotlib.patches import FancyBboxPatch, Rectangle

from .schematic import INK, MUTED


def _luminance(color):
    def ch(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(c) for c in to_rgb(color))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def text_on(color):
    """White or near-black, whichever reaches the higher WCAG contrast on ``color``."""
    L = _luminance(color)
    white = 1.05 / (L + 0.05)
    black = (L + 0.05) / 0.05
    return "white" if white >= max(4.5, black) else INK


def validate_tasks(tasks, n_periods):
    for t in tasks:
        s, e = t["start"], t["end"]
        if not (0 <= s < e <= n_periods):
            raise ValueError(f"task {t['name']!r} span {s}..{e} outside 0..{n_periods}")
    return True


def gantt_plot(ax, tasks, *, n_periods, groups, periods_per_group=2, milestones=(),
               bar_height=0.58, label_size=6.0, inner_size=5.5, group_size=6.0,
               milestone_color="#B2182B", band_colors=("#F2F2F2", "#FFFFFF"), radius=0.12,
               body_lines=False):
    """Draw tasks (dicts with name, start, end, color, optional text) on ``ax``.

    Coordinates: x in periods (0..n_periods), one row per task from the top. ``groups``
    labels each block of ``periods_per_group`` periods (for example years). Milestones
    are ``(period, label)`` pairs drawn under the last task.

    Group boundaries are shown by alternating bands. Period lines run only through the
    header (minor periods as short ticks under it), so no stroke crosses bar text or
    milestone labels; ``body_lines=True`` restores full-height lines.
    """
    validate_tasks(tasks, n_periods)
    n = len(tasks)
    top = n - 0.5
    bottom = -1.4 if milestones else -0.5
    for g, label in enumerate(groups):
        x0 = g * periods_per_group
        ax.add_patch(Rectangle((x0, bottom), periods_per_group, top - bottom + 0.9,
                               fc=band_colors[g % 2], ec="none", zorder=0))
        ax.text(x0 + periods_per_group / 2, top + 0.45, label, ha="center", va="center",
                fontsize=group_size, fontweight="bold", color=INK)
    for p in range(n_periods + 1):
        major = p % periods_per_group == 0
        if body_lines:
            y0, y1 = bottom, (top + 0.9 if major else top)
        else:
            y0, y1 = (top, top + 0.9) if major else (top - 0.18, top)
        ax.plot([p, p], [y0, y1], color="#BDBDBD" if major else "#9A9A9A",
                lw=0.5 if major else 0.4, zorder=0.5)
    ax.plot([0, n_periods], [top, top], color=MUTED, lw=0.5, zorder=1)
    for i, t in enumerate(tasks):
        y = n - 1 - i
        ax.add_patch(FancyBboxPatch((t["start"] + 0.04, y - bar_height / 2), t["end"] - t["start"] - 0.08,
                                    bar_height, boxstyle=f"round,pad=0,rounding_size={radius}",
                                    fc=t["color"], ec="none", zorder=2))
        if t.get("text"):
            ax.text((t["start"] + t["end"]) / 2, y, t["text"], ha="center", va="center",
                    fontsize=inner_size, color=text_on(t["color"]), zorder=3)
    if milestones:
        ym = -0.95
        for p, label in milestones:
            ax.plot([p], [ym], marker="D", ms=3.2, color=milestone_color, mew=0, zorder=3, clip_on=False)
            ax.text(p - 0.12, ym, label, ha="right", va="center", fontsize=inner_size,
                    color=milestone_color, fontweight="bold", zorder=3)
    ax.set_xlim(0, n_periods)
    ax.set_ylim(bottom, top + 0.9)
    ax.set_yticks(range(n))
    ax.set_yticklabels([t["name"] for t in reversed(tasks)], fontsize=label_size, color=INK)
    ax.tick_params(axis="y", length=0, pad=2)
    ax.set_xticks([])
    for side in ("top", "right", "bottom", "left"):
        ax.spines[side].set_visible(False)
    return ax
