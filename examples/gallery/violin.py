"""Violins with median and quartiles for skewed data. Simulated data."""
import matplotlib.pyplot as plt
import numpy as np

from evifig.export import export_figure
from evifig.journal import load_profile
from evifig.plots import violin_plot
from evifig.qa import require_final_size
from evifig.styles import apply_style, mm_to_inch

colors = apply_style(load_profile("nature"))

# Simulated: right-skewed biomarker in three groups of 60
rng = np.random.default_rng(23)
groups = np.repeat(["Healthy", "Mild", "Severe"], 60)
values = np.r_[rng.lognormal(1.0, 0.35, 60), rng.lognormal(1.4, 0.45, 60), rng.lognormal(1.9, 0.5, 60)]

fig, ax = plt.subplots(figsize=(mm_to_inch(70), mm_to_inch(60)))
violin_plot(ax, groups, values, show_points=True)
ax.set_ylabel("Biomarker (ng/mL)")
fig.tight_layout()
require_final_size(fig)
export_figure(fig, "output/gallery/violin")
