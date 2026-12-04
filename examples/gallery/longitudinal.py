"""Mean score over time with 95% CI bands, one line per arm. Simulated data."""
import matplotlib.pyplot as plt
import numpy as np

from pubfigure.export import export_figure
from pubfigure.journal import load_profile
from pubfigure.plots import longitudinal_plot
from pubfigure.qa import require_final_size
from pubfigure.styles import apply_style, mm_to_inch

colors = apply_style(load_profile("nature"))
plt.rcParams["lines.markersize"] = 3

# Simulated: 60 participants per arm, scores measured at five visits
rng = np.random.default_rng(3)
weeks = np.array([0, 2, 4, 8, 12])
fig, ax = plt.subplots(figsize=(mm_to_inch(89), mm_to_inch(60)))
for name, slope, color in [("Control", -0.15, colors["control"]),
                           ("Treatment", -0.45, colors["intervention"])]:
    baseline = rng.normal(20, 3, 60)
    scores = baseline[:, None] + slope * weeks + rng.normal(0, 2, (60, len(weeks)))
    mean = scores.mean(axis=0)
    half = 1.96 * scores.std(axis=0, ddof=1) / np.sqrt(len(scores))
    longitudinal_plot(ax, weeks, mean, mean - half, mean + half, label=name, color=color)

ax.set(xlabel="Week", ylabel="Symptom score, mean (95% CI)", xticks=weeks)
ax.legend(frameon=False)
fig.tight_layout()
require_final_size(fig)
export_figure(fig, "output/gallery/longitudinal")
