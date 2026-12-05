"""Each observation with the group mean and 95% CI. Simulated data."""
import matplotlib.pyplot as plt
import numpy as np

from evifig.export import export_figure
from evifig.journal import load_profile
from evifig.plots import mean_error_plot
from evifig.qa import require_final_size
from evifig.styles import apply_style, mm_to_inch

colors = apply_style(load_profile("nature"))

# Simulated: three groups of 22 to 24 participants
rng = np.random.default_rng(31)
groups = np.repeat(["Placebo", "Low dose", "High dose"], [24, 22, 23])
values = np.r_[rng.normal(4.1, 1.6, 24), rng.normal(5.0, 1.7, 22), rng.normal(6.2, 1.5, 23)]

fig, ax = plt.subplots(figsize=(mm_to_inch(70), mm_to_inch(60)))
mean_error_plot(ax, groups, values, error="ci95",
                colors=[colors["control"], colors["intervention_secondary"], colors["intervention"]])
ax.set_ylabel("Change from baseline (points)")
fig.tight_layout()
require_final_size(fig)
export_figure(fig, "output/gallery/mean_error")
