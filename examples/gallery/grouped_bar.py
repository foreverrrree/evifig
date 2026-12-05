"""Adverse event percentages by arm with Wilson 95% CIs. Simulated counts."""
import matplotlib.pyplot as plt
import numpy as np

from evifig.export import export_figure
from evifig.journal import load_profile
from evifig.plots import grouped_bar_plot, wilson_interval
from evifig.qa import require_final_size
from evifig.styles import apply_style, mm_to_inch

colors = apply_style(load_profile("nature"))

# Simulated counts: participants with each adverse event, out of 120 per arm
events = ["Nausea", "Headache", "Dizziness", "Fatigue"]
counts = {"Placebo": [9, 14, 6, 11], "Treatment": [21, 17, 13, 12]}
cat, arm, pct, lo, hi = [], [], [], [], []
for a, ks in counts.items():
    for e, k in zip(events, ks):
        low, high = wilson_interval(k, 120)
        cat.append(e); arm.append(a); pct.append(100 * k / 120)
        lo.append(100 * low); hi.append(100 * high)

fig, ax = plt.subplots(figsize=(mm_to_inch(89), mm_to_inch(58)))
grouped_bar_plot(ax, cat, arm, pct, lower=lo, upper=hi,
                 colors=[colors["control"], colors["intervention"]])
ax.set_ylabel("Participants (%)")
fig.tight_layout()
require_final_size(fig)
export_figure(fig, "output/gallery/grouped_bar")
