"""Two measurements per participant joined by a line, with means and 95% CIs. Simulated data."""
import matplotlib.pyplot as plt
import numpy as np

from evifig.export import export_figure
from evifig.journal import load_profile
from evifig.plots import paired_plot
from evifig.qa import require_final_size
from evifig.styles import apply_style, mm_to_inch

colors = apply_style(load_profile("nature"))

# Simulated: 18 participants measured at baseline and week 8
rng = np.random.default_rng(17)
before = rng.normal(52, 8, 18)
after = before - rng.normal(6, 5, 18)

fig, ax = plt.subplots(figsize=(mm_to_inch(55), mm_to_inch(60)))
paired_plot(ax, before, after, labels=("Baseline", "Week 8"), color=colors["intervention"])
ax.set_ylabel("Symptom score")
fig.tight_layout()
require_final_size(fig)
export_figure(fig, "output/gallery/paired")
