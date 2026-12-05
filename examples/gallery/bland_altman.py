"""Bland-Altman plot: bias and 95% limits of agreement. Simulated data."""
import matplotlib.pyplot as plt
import numpy as np

from evifig.export import export_figure
from evifig.journal import load_profile
from evifig.plots import bland_altman_plot
from evifig.qa import require_final_size
from evifig.styles import apply_style, mm_to_inch

colors = apply_style(load_profile("nature"))

# Simulated: 60 participants measured by two devices, device A reads 1.2 higher
rng = np.random.default_rng(43)
truth = rng.uniform(90, 160, 60)
device_a = truth + 1.2 + rng.normal(0, 2.5, 60)
device_b = truth + rng.normal(0, 2.5, 60)

fig, ax = plt.subplots(figsize=(mm_to_inch(89), mm_to_inch(60)))
bland_altman_plot(ax, device_a, device_b, color=colors["intervention"])
ax.set_xlabel("Mean of devices A and B (mmHg)")
ax.set_ylabel("Device A − device B (mmHg)")
fig.tight_layout()
require_final_size(fig)
export_figure(fig, "output/gallery/bland_altman")
