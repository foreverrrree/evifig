"""Correlation heatmap: diverging map fixed at -1 to 1, values in the lower triangle. Simulated data."""
import matplotlib.pyplot as plt
import numpy as np

from evifig.export import export_figure
from evifig.journal import load_profile
from evifig.plots import heatmap_plot
from evifig.qa import require_final_size
from evifig.styles import apply_style, mm_to_inch

apply_style(load_profile("nature"))

# Simulated: six markers driven by two shared factors, 300 samples
rng = np.random.default_rng(13)
names = [f"Marker {c}" for c in "ABCDEF"]
loadings = np.array([[0.9, 0.0], [0.8, 0.2], [0.6, -0.4], [0.0, 0.9], [-0.3, 0.7], [0.1, 0.1]])
x = rng.normal(size=(300, 2)) @ loadings.T + rng.normal(scale=0.5, size=(300, 6))
corr = np.corrcoef(x, rowvar=False)

fig, ax = plt.subplots(figsize=(mm_to_inch(89), mm_to_inch(66)))
upper = np.triu(np.ones_like(corr, dtype=bool), k=1)
heatmap_plot(ax, corr, row_labels=names, col_labels=names, cmap="RdBu_r", vmin=-1, vmax=1,
             annotate=True, mask=upper, colorbar_label="Pearson r")
fig.tight_layout()
require_final_size(fig)
export_figure(fig, "output/gallery/heatmap")
