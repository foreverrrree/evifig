"""Cumulative incidence of relapse with death as a competing event. Simulated data."""
import matplotlib.pyplot as plt
import numpy as np

from evifig.export import export_figure
from evifig.journal import load_profile
from evifig.plots import cumulative_incidence_plot
from evifig.qa import require_final_size
from evifig.styles import apply_style, mm_to_inch

colors = apply_style(load_profile("nature"))

# Simulated: event 1 = relapse, event 2 = death without relapse, 0 = censored
rng = np.random.default_rng(47)
n = 200
arm = np.repeat(["Standard", "New regimen"], n)
relapse = np.r_[rng.exponential(30, n), rng.exponential(48, n)]
death = rng.exponential(60, 2 * n)
censor = rng.uniform(24, 60, 2 * n)
time = np.minimum.reduce([relapse, death, censor])
event = np.select([time == relapse, time == death], [1, 2], 0)

fig, ax = plt.subplots(figsize=(mm_to_inch(80), mm_to_inch(60)))
cumulative_incidence_plot(ax, time, event, groups=arm, cause=1,
                          colors=[colors["control"], colors["intervention"]])
ax.set_xlabel("Months")
ax.set_ylabel("Cumulative incidence of relapse")
fig.tight_layout()
require_final_size(fig)
export_figure(fig, "output/gallery/cumulative_incidence")
