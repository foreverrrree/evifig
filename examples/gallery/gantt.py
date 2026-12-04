"""Three-year project timeline with milestones."""
import matplotlib.pyplot as plt

from pubfigure.export import export_figure
from pubfigure.journal import load_profile
from pubfigure.plots import gantt_plot
from pubfigure.qa import require_final_size
from pubfigure.styles import apply_style, mm_to_inch

colors = apply_style(load_profile("nature"))

tasks = [
    {"name": "Protocol and ethics", "start": 0, "end": 1, "color": colors["neutral"], "text": "IRB"},
    {"name": "Recruitment", "start": 1, "end": 4, "color": colors["intervention"], "text": "Enrolment"},
    {"name": "Follow-up", "start": 2, "end": 5, "color": colors["intervention_secondary"]},
    {"name": "Analysis", "start": 4, "end": 6, "color": colors["benefit"], "text": "SAP locked"},
    {"name": "Reporting", "start": 5, "end": 6, "color": "#E6E6E6", "text": "Paper"},
]

fig, ax = plt.subplots(figsize=(mm_to_inch(150), mm_to_inch(42)))
gantt_plot(ax, tasks, n_periods=6, groups=["Year 1", "Year 2", "Year 3"],
           milestones=[(1, "Approval"), (4, "Last visit"), (6, "Final report")])
fig.tight_layout()
require_final_size(fig)
export_figure(fig, "output/gallery/gantt")
