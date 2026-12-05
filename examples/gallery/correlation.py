"""Scatter plot with least-squares line, 95% confidence band and Pearson r. Simulated data."""
import matplotlib.pyplot as plt
import numpy as np

from evifig.export import export_figure
from evifig.journal import load_profile
from evifig.plots import correlation_plot
from evifig.qa import require_final_size
from evifig.styles import apply_style, mm_to_inch

colors = apply_style(load_profile("nature"))

# Simulated: two markers measured in 80 participants, true correlation 0.6
rng = np.random.default_rng(37)
x, y = rng.multivariate_normal([10, 25], [[4, 3.6], [3.6, 9]], 80).T

fig, ax = plt.subplots(figsize=(mm_to_inch(60), mm_to_inch(58)))
correlation_plot(ax, x, y, color=colors["intervention"])
ax.set_xlabel("Marker A (mg/L)")
ax.set_ylabel("Marker B (mg/L)")
fig.tight_layout()
require_final_size(fig)
export_figure(fig, "output/gallery/correlation")
