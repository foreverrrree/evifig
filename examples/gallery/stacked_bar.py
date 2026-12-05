"""Likert responses as 100% stacked bars. Simulated data."""
import matplotlib.pyplot as plt
import numpy as np

from evifig.export import export_figure
from evifig.journal import load_profile
from evifig.plots import stacked_bar_plot
from evifig.qa import require_final_size
from evifig.styles import apply_style, mm_to_inch

colors = apply_style(load_profile("nature"))

# Simulated: counts of each response to four questionnaire items, 150 respondents
items = ["Easy to use", "Fits my workflow", "Results were clear", "Would recommend"]
levels = ["Strongly disagree", "Disagree", "Neutral", "Agree", "Strongly agree"]
counts = [[6, 14, 25, 61, 44], [12, 27, 38, 49, 24], [4, 10, 21, 66, 49], [9, 15, 30, 54, 42]]
cat = [i for i in items for _ in levels]
seg = levels * len(items)
val = [c for row in counts for c in row]

fig, ax = plt.subplots(figsize=(mm_to_inch(140), mm_to_inch(46)))
stacked_bar_plot(ax, cat, seg, val, segment_order=levels,
                 colors=["#B2182B", "#EF8A62", "#D9D9D9", "#67A9CF", "#2166AC"])
ax.set_xlabel("Respondents (%)")
fig.tight_layout()
require_final_size(fig)
export_figure(fig, "output/gallery/stacked_bar")
