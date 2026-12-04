"""What the final-size audit reports when a 180 mm figure is placed at 157 mm."""
from pubfigure.plots import box, mm_canvas
from pubfigure.qa import audit_final_size

fig, ax = mm_canvas(180, 30)
box(ax, 2, 8, 40, 14, "Recruitment and consent", size=5.5)
box(ax, 50, 8, 12, 14, "Follow-up visits", size=6)

for width in (180, 157):
    report = audit_final_size(fig, placed_width_mm=width)
    print(width, "mm:", report["status"], "smallest text", report["min_effective_pt"], "pt")
    for finding in report["findings"]:
        print("   ", finding["check"], "|", finding["text"], "|", finding.get("effective_pt", ""))
