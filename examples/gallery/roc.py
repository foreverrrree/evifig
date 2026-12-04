"""ROC curve with the AUC in the legend. Simulated data."""
import matplotlib.pyplot as plt
import numpy as np

from pubfigure.export import export_figure
from pubfigure.journal import load_profile
from pubfigure.plots import roc_plot
from pubfigure.qa import require_final_size
from pubfigure.styles import apply_style, mm_to_inch

colors = apply_style(load_profile("nature"))

# Simulated: 200 negatives and 120 positives, scores shifted by 1.3 SD
rng = np.random.default_rng(11)
truth = np.r_[np.zeros(200, dtype=int), np.ones(120, dtype=int)]
score = np.r_[rng.normal(0.0, 1.0, 200), rng.normal(1.3, 1.0, 120)]

fig, ax = plt.subplots(figsize=(mm_to_inch(60), mm_to_inch(60)))
ax, auc = roc_plot(ax, truth, score, color=colors["intervention"])   # truth is 0 or 1
ax.set_aspect("equal")
fig.tight_layout()
require_final_size(fig)
export_figure(fig, "output/gallery/roc")
print(f"AUC = {auc:.3f}")
