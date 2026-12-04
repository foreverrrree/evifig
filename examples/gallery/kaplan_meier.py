"""Kaplan-Meier curves for two arms. Simulated data."""
import matplotlib.pyplot as plt
import numpy as np

from pubfigure.export import export_figure
from pubfigure.journal import load_profile
from pubfigure.plots import kaplan_meier_plot
from pubfigure.qa import require_final_size
from pubfigure.styles import apply_style, mm_to_inch

colors = apply_style(load_profile("nature"))

# Simulated: exponential event times, censoring between 12 and 36 months
rng = np.random.default_rng(7)
n = 150
arm = np.repeat(["Control", "Treatment"], n)
event_time = np.r_[rng.exponential(20, n), rng.exponential(32, n)]
censor_time = rng.uniform(12, 36, 2 * n)
time = np.minimum(event_time, censor_time)
event = (event_time <= censor_time).astype(int)

fig, ax = plt.subplots(figsize=(mm_to_inch(89), mm_to_inch(60)))
kaplan_meier_plot(ax, time, event, groups=arm,
                  colors=[colors["control"], colors["intervention"]])
ax.set_xlabel("Months since randomization")
fig.tight_layout()
require_final_size(fig)
export_figure(fig, "output/gallery/kaplan_meier")
