"""Kaplan-Meier curves with 95% bands, censoring ticks and numbers at risk. Simulated data."""
import matplotlib.pyplot as plt
import numpy as np

from evifig.export import export_figure
from evifig.journal import load_profile
from evifig.plots import kaplan_meier_plot, number_at_risk_table
from evifig.qa import require_final_size
from evifig.styles import apply_style, mm_to_inch

colors = apply_style(load_profile("nature"))

# Simulated: same design as kaplan_meier.py
rng = np.random.default_rng(7)
n = 150
arm = np.repeat(["Control", "Treatment"], n)
event_time = np.r_[rng.exponential(20, n), rng.exponential(32, n)]
censor_time = rng.uniform(12, 36, 2 * n)
time = np.minimum(event_time, censor_time)
event = (event_time <= censor_time).astype(int)

fig, (ax, ax_risk) = plt.subplots(2, 1, sharex=True, figsize=(mm_to_inch(89), mm_to_inch(80)),
                                  gridspec_kw={"height_ratios": [4, 1]})
pal = [colors["control"], colors["intervention"]]
kaplan_meier_plot(ax, time, event, groups=arm, colors=pal, ci=True, censor_marks=True)
ax.set_xticks(range(0, 37, 6))
ax.set_xlabel("Months since randomization")
ax.tick_params(axis="x", labelbottom=True)
number_at_risk_table(ax_risk, time, arm, colors=pal)
fig.tight_layout(h_pad=0.6)
require_final_size(fig)
export_figure(fig, "output/gallery/km_risk_table")
