"""Calibration plot by risk decile, with Wilson 95% CIs and the spread of predictions. Simulated data."""
import matplotlib.pyplot as plt
import numpy as np

from evifig.export import export_figure
from evifig.journal import load_profile
from evifig.plots import calibration_plot
from evifig.qa import require_final_size
from evifig.styles import apply_style, mm_to_inch

colors = apply_style(load_profile("nature"))

# Simulated: 1,500 patients; the model slightly overestimates high risks
rng = np.random.default_rng(73)
lp = rng.normal(-1.2, 1.1, 1500)
predicted = 1 / (1 + np.exp(-lp))
observed = 1 / (1 + np.exp(-(0.8 * lp - 0.15)))
outcome = (rng.random(1500) < observed).astype(int)

fig, ax = plt.subplots(figsize=(mm_to_inch(62), mm_to_inch(62)))
calibration_plot(ax, outcome, predicted, bins=10, color=colors["intervention"])
fig.tight_layout()
require_final_size(fig)
export_figure(fig, "output/gallery/calibration")
