"""Protocol schematic drawn in millimetres, checked at the width a grant
template will place it (157 mm). No data: the trend sketch has no y scale."""
from pubfigure.export import export_figure
from pubfigure.journal import load_profile
from pubfigure.plots import arrow, box, inset_mm, mini_trend, mm_canvas, panel_label
from pubfigure.qa import require_final_size
from pubfigure.styles import apply_style

colors = apply_style(load_profile("nature"))
blue, grey = colors["intervention"], colors["control"]

fig, ax = mm_canvas(180, 52)

# a, design: eligibility -> randomisation -> two arms -> primary endpoint
panel_label(ax, 0, 51.5, "a", "Design")
box(ax, 2, 22, 30, 12, "Eligible adults\nwith condition X")
arrow(ax, (32.5, 28), (40, 28))
box(ax, 40.5, 22, 24, 12, "Randomization\n1:1", weight="bold")
arrow(ax, (65, 30), (73, 38))
arrow(ax, (65, 26), (73, 18))
box(ax, 73.5, 33, 30, 10, "Intervention\n12 weeks", fill="#E8F1F8", edge=blue)
box(ax, 73.5, 13, 30, 10, "Usual care\n12 weeks", fill="#F1F2F4", edge=grey)
arrow(ax, (104, 38), (112, 30))
arrow(ax, (104, 18), (112, 26))
box(ax, 112.5, 22, 24, 12, "Primary endpoint\nat week 12")

# b, hypothesis: an unscaled sketch, so the y axis carries no values
panel_label(ax, 142, 51.5, "b", "Hypothesis")
sub = inset_mm(fig, ax, 144, 10, 16, 30)          # a real axes placed in millimetres
mini_trend(sub, [0, 4, 8, 12],
           [{"y": [1.0, 0.95, 0.9, 0.88], "color": grey, "label": "Usual care",
             "label_xy": (13, 0.88)},
            {"y": [1.0, 0.8, 0.62, 0.5], "color": blue, "label": "Intervention",
             "label_xy": (13, 0.5), "weight": "bold"}],
           xticklabels=["0", "4", "8", "12"], label_size=6, tick_size=6)
sub.set_xlabel("Week", fontsize=6, labelpad=1)

report = require_final_size(fig, placed_width_mm=157)
print(report["status"], report["min_effective_pt"], "pt at 157 mm")   # PASS 5.23 pt at 157 mm
export_figure(fig, "output/gallery/schematic")
