"""Contour-enhanced funnel plot for a ratio measure. Simulated data."""
import matplotlib.pyplot as plt
import numpy as np

from evifig.export import export_figure
from evifig.journal import load_profile
from evifig.plots import funnel_plot
from evifig.qa import require_final_size
from evifig.styles import apply_style, mm_to_inch

colors = apply_style(load_profile("nature"))

# Simulated: 18 trials, risk ratio around 1.3, small trials missing on the left
rng = np.random.default_rng(79)
se = rng.uniform(0.07, 0.45, 18)
log_rr = np.log(1.3) + rng.normal(0, se) + 0.6 * (se - 0.2)
rr = np.exp(log_rr)

fig, ax = plt.subplots(figsize=(mm_to_inch(89), mm_to_inch(65)))
funnel_plot(ax, rr, se, ratio=True, contours=True, xlabel="Risk ratio")
fig.tight_layout()
require_final_size(fig)
export_figure(fig, "output/gallery/funnel")
