"""Systematic review and meta-analysis plots: funnel plot, risk-of-bias traffic light and
summary, and network geometry for a network meta-analysis.
"""
import math

import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, Rectangle

from ._common import as_float, palette, same_length, text_color_on, small_pt
from ._stats import Z975, norm_ppf
from .categorical import stacked_bar_plot

# --------------------------------------------------------------------------- funnel plot


def funnel_plot(ax, estimates, se, *, ratio=True, pooled=None, null=None, color=None,
                contours=False, xlabel=None, show_pooled=True, point_size=14, legend=True):
    """Effect estimate against its standard error, most precise studies at the top.

    For ratio measures give the estimates on their natural scale (RR, OR, HR) and ``se``
    on the log scale, as meta-analysis software reports them; the x axis is then
    logarithmic. The dashed triangle is pooled +/- 1.96 SE. ``pooled`` should be the
    estimate from your meta-analysis; if it is left out, the inverse-variance fixed-effect
    estimate is used and returned so that the legend can say so. ``contours=True`` shades
    the regions where a study would be significant at P < 0.10, 0.05 and 0.01 around
    ``null`` (1 for ratios, 0 otherwise), the contour-enhanced funnel of Peters et al.
    Returns ``{"pooled", "pooled_source", "k"}``.
    """
    est = as_float("estimates", estimates)
    se = as_float("se", se)
    same_length(estimates=est, se=se)
    if np.any(~np.isfinite(se)) or np.any(se <= 0):
        raise ValueError("standard errors must be positive and finite")
    if ratio and np.any(est <= 0):
        raise ValueError("ratio estimates must be positive")
    theta = np.log(est) if ratio else est
    if pooled is None:
        w = 1.0 / se ** 2
        centre = float(np.sum(w * theta) / np.sum(w))
        source = "inverse-variance fixed effect"
    else:
        centre = math.log(pooled) if ratio else float(pooled)
        source = "given"
    null_t = 0.0 if null is None and ratio else (math.log(null) if ratio else (null or 0.0))
    tf = np.exp if ratio else (lambda v: v)
    se_max = float(se.max()) * 1.08
    s = np.linspace(0, se_max, 100)
    shades = ((0.10, "0.93", "0.05 ≤ P < 0.10"), (0.05, "0.86", "0.01 ≤ P < 0.05"),
              (0.01, "0.78", "P < 0.01"))
    if contours:
        for p, shade, _ in shades:
            z = norm_ppf(1 - p / 2)
            for side in (-1, 1):
                inner = null_t + side * z * s
                outer = null_t + side * (z * s + 50)
                ax.fill_betweenx(s, tf(np.minimum(inner, outer)), tf(np.maximum(inner, outer)),
                                 color=shade, linewidth=0, zorder=0)
    ax.plot(tf(centre - Z975 * s), s, color="0.4", lw=0.6, ls="--", zorder=1)
    ax.plot(tf(centre + Z975 * s), s, color="0.4", lw=0.6, ls="--", zorder=1)
    if show_pooled:
        ax.axvline(tf(centre), color="0.25", lw=0.7, zorder=1)
    ax.scatter(est, se, s=point_size, color=color or "#0072B2", edgecolors="white",
               linewidths=0.4, zorder=3)
    lo = min(theta.min(), centre - Z975 * se_max)
    hi = max(theta.max(), centre + Z975 * se_max)
    padx = 0.06 * (hi - lo)
    ax.set_xlim(tf(lo - padx), tf(hi + padx))
    ax.set_ylim(se_max, 0)
    if ratio:
        from .forest import set_ratio_axis
        set_ratio_axis(ax, [tf(lo - padx)], [tf(hi + padx)], null=tf(centre))
        ax.set_xlim(tf(lo - padx), tf(hi + padx))
    ax.set_ylabel("Standard error of the log ratio" if ratio else "Standard error")
    ax.set_xlabel(xlabel or ("Ratio" if ratio else "Effect"))
    if contours and legend:
        from matplotlib.patches import Patch
        handles = [Patch(fc=shade, ec="0.6", lw=0.3, label=lab) for _, shade, lab in shades[::-1]]
        ax.legend(handles=handles, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3,
                  frameon=False, handlelength=1.0, handletextpad=0.4, columnspacing=0.9,
                  borderaxespad=0.2)
    return {"pooled": float(tf(centre)), "pooled_source": source, "k": len(est)}


# ----------------------------------------------------------------------- risk of bias

ROB_TOOLS = {
    "rob2": {
        "name": "RoB 2",
        "domains": ["Bias arising from the randomization process",
                    "Bias due to deviations from intended interventions",
                    "Bias due to missing outcome data",
                    "Bias in measurement of the outcome",
                    "Bias in selection of the reported result"],
        "levels": ["Low", "Some concerns", "High", "No information"],
    },
    "robins-i": {
        "name": "ROBINS-I",
        "domains": ["Bias due to confounding",
                    "Bias due to selection of participants",
                    "Bias in classification of interventions",
                    "Bias due to deviations from intended interventions",
                    "Bias due to missing data",
                    "Bias in measurement of outcomes",
                    "Bias in selection of the reported result"],
        "levels": ["Low", "Moderate", "Serious", "Critical", "No information"],
    },
    "rob1": {
        "name": "Cochrane risk-of-bias tool (RoB 1)",
        "domains": ["Random sequence generation (selection bias)",
                    "Allocation concealment (selection bias)",
                    "Blinding of participants and personnel (performance bias)",
                    "Blinding of outcome assessment (detection bias)",
                    "Incomplete outcome data (attrition bias)",
                    "Selective reporting (reporting bias)",
                    "Other bias"],
        "levels": ["Low", "Unclear", "High"],
    },
    "quadas2": {
        "name": "QUADAS-2",
        "domains": ["Patient selection", "Index test", "Reference standard", "Flow and timing"],
        "levels": ["Low", "Unclear", "High"],
    },
}

# colour, symbol; the symbol keeps the plot readable in greyscale and for colour-blind readers
JUDGEMENTS = {
    "Low": ("#02C100", "+"),
    "Some concerns": ("#E2DF07", "−"),
    "Moderate": ("#E2DF07", "−"),
    "Unclear": ("#E2DF07", "?"),
    "High": ("#BF0000", "×"),
    "Serious": ("#BF0000", "×"),
    "Critical": ("#820000", "!"),
    "No information": ("#4EA1F7", "?"),
}
_ALIASES = {"low risk": "Low", "l": "Low", "some": "Some concerns", "sc": "Some concerns",
            "m": "Moderate", "u": "Unclear", "high risk": "High", "h": "High", "s": "Serious",
            "c": "Critical", "ni": "No information", "no info": "No information"}


def _judgement(value, tool):
    key = str(value).strip().lower()
    for name in JUDGEMENTS:
        if key == name.lower():
            key = name
            break
    else:
        key = _ALIASES.get(key, str(value))
    allowed = ROB_TOOLS[tool]["levels"]
    if key not in allowed:
        raise ValueError(f"{value!r} is not a {ROB_TOOLS[tool]['name']} judgement; "
                         f"use one of {allowed}")
    return key


def _tool(tool):
    t = str(tool).lower().replace("_", "-")
    t = {"robins": "robins-i", "rob-2": "rob2", "rob-1": "rob1", "quadas-2": "quadas2",
         "quadas": "quadas2"}.get(t, t)
    if t not in ROB_TOOLS:
        raise ValueError(f"unknown risk-of-bias tool {tool!r}; use one of {list(ROB_TOOLS)}")
    return t


def _judgement_matrix(judgements, tool, n_domains, overall):
    rows = [list(r) for r in judgements]
    want = n_domains + (1 if overall else 0)
    for i, r in enumerate(rows):
        if len(r) != want:
            raise ValueError(f"row {i + 1} has {len(r)} judgements; expected {want} "
                             f"({n_domains} domains{' + overall' if overall else ''})")
    return [[_judgement(v, tool) for v in r] for r in rows]


def _text_mm(s, size, weight="normal"):
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import TextPath
    fp = FontProperties(size=size, weight=weight)
    return TextPath((0, 0), s, prop=fp).get_extents().width * 25.4 / 72.0


def rob_traffic_light_plot(studies, judgements, *, tool="rob2", domains=None, overall=True,
                           size=6.0, row_mm=4.6, col_mm=6.5, key=True):
    """Risk-of-bias traffic light: one row per study, one column per domain.

    ``tool`` is ``"rob2"``, ``"robins-i"``, ``"rob1"`` or ``"quadas2"``; it fixes the
    allowed judgements and the default domain names. ``judgements`` holds one row per
    study, with the overall judgement last when ``overall=True``. Judgements are matched
    without regard to case ("low", "Some concerns", "serious"). Everything is laid out in
    millimetres, so the figure has a fixed size: check ``fig.get_figwidth()`` against the
    journal's column width, or set ``key=False`` and give the domain names in the legend.
    Returns ``(fig, ax)``.
    """
    from .schematic import mm_canvas
    tool = _tool(tool)
    names = list(domains) if domains is not None else ROB_TOOLS[tool]["domains"]
    studies = [str(s) for s in studies]
    matrix = _judgement_matrix(judgements, tool, len(names), overall)
    if len(matrix) != len(studies):
        raise ValueError(f"{len(studies)} studies but {len(matrix)} rows of judgements")
    heads = [f"D{i + 1}" for i in range(len(names))] + (["Overall"] if overall else [])
    widths = [max(col_mm, _text_mm(h, size, "bold") + 1.6) for h in heads]
    gap_overall = 1.5 if overall else 0.0
    pad = 1.5
    label_w = max(_text_mm(s, size) for s in studies) + 2.0
    grid_x0 = pad + label_w
    xs, x = [], grid_x0
    for i, w in enumerate(widths):
        if overall and i == len(widths) - 1:
            x += gap_overall
        xs.append(x + w / 2)
        x += w
    grid_x1 = x
    head_h = 5.0
    grid_h = len(studies) * row_mm
    line = size * 25.4 / 72.0 * 1.45
    levels = [lv for lv in ROB_TOOLS[tool]["levels"]
              if lv != "No information" or any(lv in r for r in matrix)]
    key_lines = ([f"D{i + 1}: {d}" for i, d in enumerate(names)] if key else [])
    key_w = (max([_text_mm(s, size) for s in key_lines] + [_text_mm("Judgement", size, "bold")])
             if key else 0.0)
    leg_w = max(_text_mm(lv, size) for lv in levels) + 6.0
    key_x = grid_x1 + 4.0
    if key:
        key_h = (len(key_lines) + 1) * line + 1.5 + (len(levels) + 1) * line
        width = key_x + max(key_w, leg_w) + pad
    else:
        key_h = 0.0
        legend_w = sum(4.0 + _text_mm(lv, size) + 3.0 for lv in levels)
        width = max(grid_x1, grid_x0 + legend_w) + pad
    leg_below = not key
    body_h = max(head_h + grid_h, key_h)
    height = body_h + 2 * pad + (line + 2.0 if leg_below else 0.0)
    fig, ax = mm_canvas(width, height)
    top = height - pad
    y0 = top - head_h
    r = min(row_mm, min(widths)) * 0.38
    for j, h in enumerate(heads):
        ax.text(xs[j], top - head_h / 2, h, ha="center", va="center", fontsize=size,
                fontweight="bold")
    for i, (study, row) in enumerate(zip(studies, matrix)):
        cy = y0 - (i + 0.5) * row_mm
        ax.add_patch(Rectangle((grid_x0, cy - row_mm / 2), grid_x1 - grid_x0, row_mm,
                               fc="#F2F2F2" if i % 2 == 0 else "white", ec="none", zorder=0))
        ax.text(grid_x0 - 1.5, cy, study, ha="right", va="center", fontsize=size)
        for j, v in enumerate(row):
            col, sym = JUDGEMENTS[v]
            ax.add_patch(Circle((xs[j], cy), r, fc=col, ec="none", zorder=2))
            ax.text(xs[j], cy, sym, ha="center", va="center", fontsize=size, fontweight="bold",
                    color=text_color_on(col), zorder=3)
    if overall:
        sep = xs[-1] - widths[-1] / 2 - gap_overall / 2
        ax.plot([sep, sep], [y0 - grid_h, top], color="0.6", lw=0.5)

    def legend_entry(x, y, lv):
        col, sym = JUDGEMENTS[lv]
        ax.add_patch(Circle((x + 1.6, y), 1.45, fc=col, ec="none", zorder=2))
        ax.text(x + 1.6, y, sym, ha="center", va="center", fontsize=size, fontweight="bold",
                color=text_color_on(col), zorder=3)
        ax.text(x + 4.0, y, lv, ha="left", va="center", fontsize=size)
        return 4.0 + _text_mm(lv, size) + 3.0

    if key:
        y = top - line / 2
        ax.text(key_x, y, "Domains", ha="left", va="center", fontsize=size, fontweight="bold")
        for s in key_lines:
            y -= line
            ax.text(key_x, y, s, ha="left", va="center", fontsize=size)
        y -= line + 1.5
        ax.text(key_x, y, "Judgement", ha="left", va="center", fontsize=size, fontweight="bold")
        for lv in levels:
            y -= line
            legend_entry(key_x, y, lv)
    else:
        x, y = grid_x0, pad + line / 2
        for lv in levels:
            x += legend_entry(x, y, lv)
    return fig, ax


def rob_summary_plot(ax, judgements, *, tool="rob2", domains=None, overall=True, weights=None,
                     show_values=True, legend=True):
    """Share of studies with each judgement, per domain, as 100% stacked bars.

    ``weights`` (for example the meta-analysis weights) makes the shares weighted. The
    returned table holds the percentage for each domain and judgement.
    """
    tool = _tool(tool)
    names = list(domains) if domains is not None else ROB_TOOLS[tool]["domains"]
    matrix = _judgement_matrix(judgements, tool, len(names), overall)
    w = np.ones(len(matrix)) if weights is None else as_float("weights", weights)
    if len(w) != len(matrix):
        raise ValueError("one weight per study is needed")
    rows = names + (["Overall risk of bias"] if overall else [])
    levels = [lv for lv in ROB_TOOLS[tool]["levels"] if any(lv in r for r in matrix)]
    cats, segs, vals = [], [], []
    for j, d in enumerate(rows):
        for lv in levels:
            cats.append(d)
            segs.append(lv)
            vals.append(float(sum(wi for wi, r in zip(w, matrix) if r[j] == lv)))
    return stacked_bar_plot(ax, cats, segs, vals, percent=True,
                            colors=[JUDGEMENTS[lv][0] for lv in levels], category_order=rows,
                            segment_order=levels, show_values=show_values, min_label=9,
                            legend=legend)


# ------------------------------------------------------------------- network geometry


def network_plot(ax, comparisons, *, n_studies=None, sizes=None, nodes=None, colors=None,
                 node_scale=1.0, edge_scale=1.0, edge_labels=False, label_size=None,
                 start_angle=90.0):
    """Network of treatments compared in a network meta-analysis.

    ``comparisons`` is a list of ``(treatment_a, treatment_b)`` pairs, one per direct
    comparison; ``n_studies`` gives how many studies made each comparison (line width).
    ``sizes`` maps a treatment to its number of participants (node area). Treatments are
    placed on a circle in the order of ``nodes`` (or first appearance). Returns the node
    positions.
    """
    pairs = [(str(a), str(b)) for a, b in comparisons]
    k = np.ones(len(pairs)) if n_studies is None else as_float("n_studies", n_studies)
    if len(k) != len(pairs):
        raise ValueError("one study count per comparison is needed")
    order = [str(x) for x in nodes] if nodes is not None else \
        list(dict.fromkeys([t for p in pairs for t in p]))
    missing = sorted({t for p in pairs for t in p} - set(order))
    if missing:
        raise ValueError(f"treatments missing from nodes: {missing}")
    ang = np.deg2rad(start_angle) - 2 * np.pi * np.arange(len(order)) / len(order)
    pos = {t: (math.cos(a), math.sin(a)) for t, a in zip(order, ang)}
    kmax = k.max()
    for (a, b), kk in zip(pairs, k):
        (x0, y0), (x1, y1) = pos[a], pos[b]
        ax.plot([x0, x1], [y0, y1], color="0.45", lw=(0.6 + 2.6 * kk / kmax) * edge_scale,
                solid_capstyle="round", zorder=1)
        if edge_labels:
            ax.text((x0 + x1) / 2, (y0 + y1) / 2, f"{int(kk)}", ha="center", va="center",
                    fontsize=small_pt(), zorder=3,
                    bbox={"boxstyle": "round,pad=0.15", "fc": "white", "ec": "none"})
    sz = {t: 1.0 for t in order} if sizes is None else {str(t): float(v) for t, v in sizes.items()}
    smax = max(sz.get(t, 0.0) for t in order) or 1.0
    cols = palette(len(order), colors or ["#0072B2"])
    for t, c, a in zip(order, cols, ang):
        area = (25 + 220 * sz.get(t, 0.0) / smax) * node_scale
        ax.scatter(*pos[t], s=area, color=c, edgecolors="white", linewidths=0.6, zorder=2)
        # label just outside the node, along the spoke; scatter size is an area in pt^2
        ca, sa = math.cos(a), math.sin(a)
        off = math.sqrt(area) / 2 + 2.5
        ha = "left" if ca > 0.25 else ("right" if ca < -0.25 else "center")
        va = "bottom" if sa > 0.25 else ("top" if sa < -0.25 else "center")
        ax.annotate(t, pos[t], xytext=(off * ca, off * sa), textcoords="offset points",
                    ha=ha, va=va, fontsize=label_size)
    ax.set_xlim(-1.6, 1.6)
    ax.set_ylim(-1.35, 1.35)
    ax.set_aspect("equal")
    ax.axis("off")
    return pos
