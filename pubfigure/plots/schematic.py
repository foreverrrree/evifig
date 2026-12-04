"""Schematic primitives drawn at final physical size.

A schematic canvas is one full-bleed axes whose data units are millimetres of the
final figure (x to the right, y upwards). Everything placed on it, boxes, arrows,
icons, inset plots, therefore has a size that can be checked against the journal's
glyph floor and line-weight rules without guessing a later scale factor.

Boxes remember the text they hold (``text._pf_container``) so that
``pubfigure.qa.final_size.audit_final_size`` can fail a figure whose label spills
out of its box.
"""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

MM_PER_PT = 25.4 / 72.0
INK = "#1A1A1A"
MUTED = "#4D4D4D"
HAIR = "#9A9A9A"


def pt_to_mm(pt):
    return pt * MM_PER_PT


def mm_canvas(width_mm, height_mm):
    """Figure of the final size with one axes in millimetre units, axis off."""
    fig = plt.figure(figsize=(width_mm / 25.4, height_mm / 25.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, width_mm)
    ax.set_ylim(0, height_mm)
    ax.axis("off")
    ax._pf_canvas_mm = (width_mm, height_mm)
    return fig, ax


def panel_label(ax, x, y, letter, title=None, *, size=8.0, title_size=6.5,
                color=INK, title_color=INK, gap_mm=1.0):
    """Bold panel letter with its top-left corner at (x, y) mm, title beside it."""
    lab = ax.text(x, y, letter, ha="left", va="top", fontsize=size, fontweight="bold", color=color)
    out = [lab]
    if title:
        dx = pt_to_mm(size) * 0.72 + gap_mm
        dy = pt_to_mm(size - title_size) * 0.55
        out.append(ax.text(x + dx, y - dy, title, ha="left", va="top", fontsize=title_size,
                           fontweight="bold", color=title_color))
    return out


def box(ax, x, y, w, h, text=None, *, size=6.0, weight="normal", color=INK, edge=MUTED,
        fill="white", lw=0.6, radius=0.6, ha="center", va="center", pad_mm=0.8,
        linespacing=1.15, zorder=2, text_zorder=4):
    """Rectangle with lower-left corner (x, y) mm and optional centred or left text."""
    if radius > 0:
        patch = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={radius}",
                               fc=fill, ec=edge if edge else "none", lw=lw if edge else 0, zorder=zorder)
    else:
        patch = Rectangle((x, y), w, h, fc=fill, ec=edge if edge else "none", lw=lw if edge else 0,
                          zorder=zorder)
    ax.add_patch(patch)
    t = None
    if text is not None:
        tx = {"center": x + w / 2, "left": x + pad_mm, "right": x + w - pad_mm}[ha]
        ty = {"center": y + h / 2, "top": y + h - pad_mm, "bottom": y + pad_mm}[va]
        t = ax.text(tx, ty, text, ha=ha, va="center" if va == "center" else va, fontsize=size,
                    fontweight=weight, color=color, linespacing=linespacing, zorder=text_zorder)
        t._pf_container = patch
        t._pf_container_pad_mm = min(pad_mm, 0.4)
    return patch, t


def arrow(ax, p0, p1, *, color=MUTED, lw=0.6, head=3.5, style="-|>", shrink_mm=0.0, zorder=3,
          connectionstyle="arc3"):
    """Straight or curved arrow from p0 to p1 (mm); head size in points."""
    a = FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=head * 1.6, lw=lw, color=color,
                        shrinkA=shrink_mm / MM_PER_PT, shrinkB=shrink_mm / MM_PER_PT,
                        connectionstyle=connectionstyle, zorder=zorder)
    ax.add_patch(a)
    return a


def icon(ax, img, x, y, h, *, anchor="center", zorder=3):
    """Place an RGBA icon image ``h`` mm tall; width follows the image aspect."""
    ih, iw = img.shape[:2]
    w = h * iw / ih
    if anchor == "center":
        x0, y0 = x - w / 2, y - h / 2
    elif anchor == "lower left":
        x0, y0 = x, y
    elif anchor == "left":
        x0, y0 = x, y - h / 2
    else:
        raise ValueError(f"unknown anchor {anchor}")
    im = ax.imshow(img, extent=(x0, x0 + w, y0, y0 + h), interpolation="lanczos", zorder=zorder)
    im._pf_icon = True  # final_size QA checks icons against text
    ax.set_xlim(*ax.get_xlim())
    ax.set_ylim(*ax.get_ylim())
    ax.set_aspect("auto")
    return im, w


def image_panel(ax, img, x, y, w, h, *, align="center", frame=None, lw=0.5):
    """Fit a raster image inside the (x, y, w, h) mm box, preserving aspect ratio."""
    ih, iw = img.shape[:2]
    scale = min(w / iw, h / ih)
    dw, dh = iw * scale, ih * scale
    if align == "center":
        x0, y0 = x + (w - dw) / 2, y + (h - dh) / 2
    elif align == "top":
        x0, y0 = x + (w - dw) / 2, y + h - dh
    else:
        x0, y0 = x, y + h - dh
    ax.imshow(img, extent=(x0, x0 + dw, y0, y0 + dh), interpolation="lanczos", zorder=1)
    if frame:
        ax.add_patch(Rectangle((x0, y0), dw, dh, fc="none", ec=frame, lw=lw, zorder=2))
    ax.set_xlim(*ax.get_xlim())
    ax.set_ylim(*ax.get_ylim())
    ax.set_aspect("auto")
    return (x0, y0, dw, dh)


def inset_mm(fig, canvas_ax, x, y, w, h):
    """Real axes occupying the (x, y, w, h) mm rectangle of a schematic canvas."""
    W, H = canvas_ax._pf_canvas_mm
    return fig.add_axes([x / W, y / H, w / W, h / H])


def mini_trend(ax, x, series, *, xticklabels=None, baseline=None, ylim=None, label_size=5.5,
               tick_size=5.5, lw=1.0):
    """Small schematic trend plot: no y scale, direct end labels, light baseline.

    ``series`` is a list of dicts with ``y``, ``color`` and optional ``label``,
    ``label_xy`` (data coordinates), ``ls``, ``lw``, ``marker`` and ``weight``.
    """
    for s in series:
        ax.plot(x, s["y"], color=s["color"], lw=s.get("lw", lw), ls=s.get("ls", "-"),
                marker=s.get("marker", "o"), ms=s.get("ms", 2.2), mew=0, zorder=s.get("zorder", 3),
                clip_on=False)
        if s.get("label"):
            lx, ly = s.get("label_xy", (x[-1], s["y"][-1]))
            ax.text(lx, ly, s["label"], fontsize=label_size, color=s.get("label_color", s["color"]),
                    fontweight=s.get("weight", "normal"), ha=s.get("ha", "left"), va=s.get("va", "center"))
    if baseline is not None:
        ax.axhline(baseline, color=HAIR, lw=0.5, zorder=1)
    ax.set_yticks([])
    for side in ("left", "right", "top"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_linewidth(0.5)
    ax.spines["bottom"].set_color(MUTED)
    ax.set_xticks(x)
    if xticklabels is not None:
        ax.set_xticklabels(xticklabels, fontsize=tick_size)
    ax.tick_params(axis="x", length=1.5, width=0.5, pad=1.2, colors=INK)
    if ylim is not None:
        ax.set_ylim(*ylim)
    ax.patch.set_alpha(0)
    return ax
