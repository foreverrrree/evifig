"""Every observation plus a box plot, by group. Simulated data."""
import matplotlib.pyplot as plt
import numpy as np

from pubfigure.export import export_figure
from pubfigure.journal import load_profile
from pubfigure.plots import distribution_plot
from pubfigure.qa import require_final_size
from pubfigure.styles import apply_style, mm_to_inch

colors = apply_style(load_profile("nature"))

# Simulated: 40 observations per group
rng = np.random.default_rng(5)
groups = np.repeat(["Placebo", "Low dose", "High dose"], 40)
values = np.r_[rng.normal(5.0, 1.2, 40), rng.normal(5.6, 1.2, 40), rng.normal(6.3, 1.3, 40)]

fig, ax = plt.subplots(figsize=(mm_to_inch(70), mm_to_inch(55)))
distribution_plot(ax, groups, values,
                  colors=[colors["control"], colors["intervention_secondary"], colors["intervention"]])
ax.set_ylabel("Biomarker level (arbitrary units)")
fig.tight_layout()
require_final_size(fig)
export_figure(fig, "output/gallery/distribution")
