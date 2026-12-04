"""Final-size QA for a figure that is placed narrower or wider than it was drawn.

A grant or journal template often scales the image to a fixed width. Every font size
then shrinks or grows by placed_width / drawn_width. This audit applies that factor
before checking the glyph floor, so a 6 pt label drawn in a 180 mm figure that the
template places at 157 mm is reported as the 5.2 pt it really is.

Checks (all on the rendered matplotlib figure, not on a PDF):

* glyph floor: every visible text artist at or above ``floor_pt`` after scaling;
* clipping: no text extends beyond the figure edge;
* text collisions: no two text boxes overlap by more than ``overlap_tol_pt``;
* containment: text drawn by ``schematic.box`` stays inside its box;
* icon collisions: an icon placed with ``schematic.icon`` touches no text and no other icon;
* palette: number of distinct saturated hues (warn above ``max_hues``).

FAIL blocks delivery, WARN needs a recorded look at final size.
"""
import colorsys
import itertools

from matplotlib.colors import to_rgba
from matplotlib.image import AxesImage
from matplotlib.text import Text


def _undrawn_tick_labels(fig):
    """Tick labels matplotlib keeps but does not draw.

    The locator usually places a tick or two beyond the view limits (40 on an axis that
    ends at 37.7). Their labels are visible Text artists that are never drawn, so they
    must not be reported as clipped or overlapping.
    """
    skip = set()
    for ax in fig.axes:
        for axis in (ax.xaxis, ax.yaxis):
            ticks = axis.get_major_ticks() + axis.get_minor_ticks()
            lo, hi = sorted(axis.get_view_interval())
            eps = (hi - lo) * 1e-9
            drawn_axis = ax.axison and axis.get_visible()
            for tick in ticks:
                loc = tick.get_loc()
                if not drawn_axis or not tick.get_visible() or loc is None or not (lo - eps <= loc <= hi + eps):
                    skip.update((id(tick.label1), id(tick.label2)))
    return skip


def _texts(fig):
    out = []
    skip = _undrawn_tick_labels(fig)
    for t in fig.findobj(Text):
        if not t.get_visible() or not t.get_text().strip():
            continue
        if id(t) in skip:
            continue
        if t.axes is not None and not t.axes.get_visible():
            continue
        out.append(t)
    return out


def _label(t):
    s = " ".join(t.get_text().split())
    return s if len(s) <= 40 else s[:37] + "..."


def _shrink(bb, d):
    from matplotlib.transforms import Bbox
    return Bbox.from_extents(bb.x0 + d, bb.y0 + d, bb.x1 - d, bb.y1 - d)


def _hues(fig):
    hues = set()
    for artist in fig.findobj():
        cols = []
        for getter in ("get_facecolor", "get_edgecolor", "get_color"):
            fn = getattr(artist, getter, None)
            if fn is None:
                continue
            try:
                c = fn()
            except Exception:
                continue
            if isinstance(c, str) or (hasattr(c, "__len__") and len(c) in (3, 4) and not hasattr(c[0], "__len__")):
                cols.append(c)
        for c in cols:
            try:
                r, g, b, a = to_rgba(c)
            except (ValueError, TypeError):
                continue
            if a < 0.05:
                continue
            h, l, s = colorsys.rgb_to_hls(r, g, b)
            if s < 0.25 or l > 0.93 or l < 0.08:
                continue
            hues.add(round(h * 24) % 24)
    return hues


def audit_final_size(fig, *, placed_width_mm=None, floor_pt=5.0, overlap_tol_pt=0.6,
                     clip_tol_pt=0.5, max_hues=6, exempt_overlap=()):
    """Return a report dict; ``status`` is PASS, WARN or FAIL."""
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    width_mm = fig.get_figwidth() * 25.4
    scale = (placed_width_mm / width_mm) if placed_width_mm else 1.0
    px_per_pt = fig.dpi / 72.0
    findings = []
    texts = _texts(fig)
    sizes = []
    boxes = {}
    for t in texts:
        eff = t.get_fontsize() * scale
        sizes.append(eff)
        if eff < floor_pt - 1e-6:
            findings.append({"level": "FAIL", "check": "glyph_floor", "text": _label(t),
                             "effective_pt": round(eff, 2)})
        bb = t.get_window_extent(renderer)
        boxes[id(t)] = bb
        fb = fig.bbox
        tol = clip_tol_pt * px_per_pt
        if bb.x0 < fb.x0 - tol or bb.x1 > fb.x1 + tol or bb.y0 < fb.y0 - tol or bb.y1 > fb.y1 + tol:
            findings.append({"level": "FAIL", "check": "clipped", "text": _label(t)})
        cont = getattr(t, "_pf_container", None)
        if cont is not None:
            pad = getattr(t, "_pf_container_pad_mm", 0.3) / 25.4 * fig.dpi
            cb = cont.get_window_extent(renderer)
            inner = _shrink(cb, pad * 0.5)
            if bb.x0 < inner.x0 or bb.x1 > inner.x1 or bb.y0 < inner.y0 or bb.y1 > inner.y1:
                findings.append({"level": "FAIL", "check": "outside_box", "text": _label(t)})
    d = overlap_tol_pt * px_per_pt
    exempt = set(exempt_overlap)
    for a, b in itertools.combinations(texts, 2):
        if a.get_text() in exempt or b.get_text() in exempt:
            continue
        ba, bb = _shrink(boxes[id(a)], d / 2), _shrink(boxes[id(b)], d / 2)
        if ba.overlaps(bb):
            findings.append({"level": "FAIL", "check": "text_overlap", "text": f"{_label(a)} | {_label(b)}"})
    icons = [im for im in fig.findobj(AxesImage) if getattr(im, "_pf_icon", False) and im.get_visible()]
    ibox = [(im, _shrink(im.get_window_extent(renderer), d / 2)) for im in icons]
    for im, ib in ibox:
        for t in texts:
            if t.get_text() in exempt:
                continue
            if ib.overlaps(_shrink(boxes[id(t)], d / 2)):
                findings.append({"level": "FAIL", "check": "icon_overlap", "text": _label(t)})
    for (_, a), (_, b) in itertools.combinations(ibox, 2):
        if a.overlaps(b):
            findings.append({"level": "FAIL", "check": "icon_overlap", "text": "two icons"})
    hues = _hues(fig)
    if max_hues is not None and len(hues) > max_hues:
        findings.append({"level": "WARN", "check": "palette", "distinct_hues": len(hues), "max": max_hues})
    status = "FAIL" if any(f["level"] == "FAIL" for f in findings) else (
        "WARN" if findings else "PASS")
    return {
        "status": status,
        "drawn_width_mm": round(width_mm, 2),
        "placed_width_mm": placed_width_mm,
        "scale": round(scale, 4),
        "floor_pt": floor_pt,
        "min_effective_pt": round(min(sizes), 2) if sizes else None,
        "n_texts": len(texts),
        "distinct_hues": len(hues),
        "findings": findings,
    }


def require_final_size(fig, **kw):
    """Raise when ``audit_final_size`` fails; return the report otherwise."""
    rep = audit_final_size(fig, **kw)
    if rep["status"] == "FAIL":
        lines = [f"{f['check']}: {f.get('text', '')} {f.get('effective_pt', '')}" for f in rep["findings"]
                 if f["level"] == "FAIL"]
        raise AssertionError("final-size QA failed:\n  " + "\n  ".join(lines[:30]))
    return rep
