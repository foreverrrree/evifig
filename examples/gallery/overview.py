"""The README overview diagram, drawn with PubFigure's own schematic API."""
from pubfigure.export import export_figure
from pubfigure.journal import load_profile
from pubfigure.plots import arrow, box, mm_canvas
from pubfigure.qa import require_final_size
from pubfigure.styles import apply_style

colors = apply_style(load_profile("nature"))
blue, green, grey = colors["intervention"], colors["benefit"], colors["control"]


def stage(x, y, w, h, title, body, *, edge=grey, fill="white"):
    box(ax, x, y, w, h, title, weight="bold", va="top", edge=edge, fill=fill, size=6.5, pad_mm=1.6)
    box(ax, x, y, w, h - 6, body, va="top", edge=None, fill="none", size=6, pad_mm=1.2)


fig, ax = mm_canvas(180, 50)

# inputs
stage(1, 30, 24, 17, "Manuscript", "DOCX, PDF,\nTXT or MD")
stage(1, 3, 24, 17, "Result files", "CSV, TSV,\nXLSX or JSON")
arrow(ax, (25.5, 38.5), (31, 33))
arrow(ax, (25.5, 11.5), (31, 21))

# pipeline
steps = [
    ("Read", "study type,\nestimates\nand 95% CI"),
    ("Cross-check", "claims against\nsource rows"),
    ("Contract", "figure.yaml,\nreview_required"),
    ("Render", "PDF, SVG\nand PNG"),
    ("QA", "font floor,\nclipping,\neditable text"),
]
x, w, gap = 31.5, 20, 4.5
for i, (title, body) in enumerate(steps):
    stage(x, 16.5, w, 18, title, body, edge=blue if title in ("Cross-check", "QA") else grey,
          fill="#E8F1F8" if title in ("Cross-check", "QA") else "white")
    if i < len(steps) - 1:
        arrow(ax, (x + w + 0.5, 25.5), (x + w + gap - 0.5, 25.5))
    x += w + gap

# outputs
arrow(ax, (x - gap + 0.5, 25.5), (x + 0.2, 25.5))
stage(x + 0.7, 16.5, 180 - x - 1.7, 18, "Review", "REPORT.md,\nlegend draft,\nqa.json, provenance", edge=green)

require_final_size(fig)
export_figure(fig, "output/gallery/overview")
