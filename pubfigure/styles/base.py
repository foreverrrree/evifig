import matplotlib as mpl
from .palettes import SEMANTIC_COLORS

def mm_to_inch(mm):
    return mm / 25.4

def apply_style(profile):
    font = profile.get("font", {})
    line = profile.get("line", {})
    family = font.get("fallback") or font.get("family") or "DejaVu Sans"
    body = font.get("body_pt", 7)
    mpl.rcParams.update({
        "font.family": family,
        "font.size": body,
        "axes.labelsize": body,
        "xtick.labelsize": max(body - 0.5, 5),
        "ytick.labelsize": max(body - 0.5, 5),
        "legend.fontsize": max(body - 0.5, 5),
        "axes.linewidth": line.get("axis_pt", 0.5),
        "lines.linewidth": line.get("data_pt", 0.8),
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "svg.fonttype": "none",
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "axes.spines.top": False,
        "axes.spines.right": False,
    })
    return SEMANTIC_COLORS
