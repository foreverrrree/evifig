"""Risk-of-bias summary: share of trials per judgement and domain, RoB 2. Illustrative judgements."""
import matplotlib.pyplot as plt
import numpy as np

from evifig.export import export_figure
from evifig.journal import load_profile
from evifig.plots import rob_summary_plot
from evifig.qa import require_final_size
from evifig.styles import apply_style, mm_to_inch

colors = apply_style(load_profile("nature"))

# The same illustrative judgements as rob_traffic_light.py
judgements = [
    ["Low", "Low", "Low", "Low", "Low", "Low"],
    ["Low", "Some concerns", "Low", "Low", "Low", "Some concerns"],
    ["Some concerns", "Low", "Low", "Some concerns", "Low", "Some concerns"],
    ["High", "Some concerns", "Low", "Low", "Some concerns", "High"],
    ["Low", "Low", "High", "Low", "Low", "High"],
    ["Low", "Low", "Low", "Some concerns", "Low", "Some concerns"],
    ["Some concerns", "High", "Some concerns", "Low", "Low", "High"],
    ["Low", "Low", "Low", "Low", "Some concerns", "Some concerns"],
]
fig, ax = plt.subplots(figsize=(mm_to_inch(150), mm_to_inch(50)))
rob_summary_plot(ax, judgements, tool="rob2")
ax.set_xlabel("Trials (%)")
fig.tight_layout()
require_final_size(fig)
export_figure(fig, "output/gallery/rob_summary")
