"""Precision-recall curves for two models, with prevalence as the no-skill line. Simulated data."""
import matplotlib.pyplot as plt
import numpy as np

from evifig.export import export_figure
from evifig.journal import load_profile
from evifig.plots import pr_curve_plot
from evifig.qa import require_final_size
from evifig.styles import apply_style, mm_to_inch

colors = apply_style(load_profile("nature"))

# Simulated: 600 cases, 20% positive, two scores of different quality
rng = np.random.default_rng(71)
truth = (rng.random(600) < 0.2).astype(int)
model_a = truth * 1.4 + rng.normal(0, 1, 600)
model_b = truth * 0.8 + rng.normal(0, 1, 600)

fig, ax = plt.subplots(figsize=(mm_to_inch(62), mm_to_inch(60)))
pr_curve_plot(ax, truth, {"Model A": model_a, "Model B": model_b},
              colors=[colors["intervention"], colors["harm"]])
fig.tight_layout()
require_final_size(fig)
export_figure(fig, "output/gallery/pr_curve")
