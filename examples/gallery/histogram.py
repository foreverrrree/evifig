"""Overlaid histograms on shared bins. Simulated data."""
import matplotlib.pyplot as plt
import numpy as np

from evifig.export import export_figure
from evifig.journal import load_profile
from evifig.plots import histogram_plot
from evifig.qa import require_final_size
from evifig.styles import apply_style, mm_to_inch

colors = apply_style(load_profile("nature"))

# Simulated: age of 400 cases and 600 controls
rng = np.random.default_rng(29)
age = np.r_[rng.normal(63, 9, 400), rng.normal(57, 11, 600)]
group = np.repeat(["Cases", "Controls"], [400, 600])

fig, ax = plt.subplots(figsize=(mm_to_inch(80), mm_to_inch(55)))
histogram_plot(ax, age, groups=group, bins=np.arange(25, 96, 5),
               colors=[colors["harm"], colors["control"]])
ax.set_xlabel("Age (years)")
fig.tight_layout()
require_final_size(fig)
export_figure(fig, "output/gallery/histogram")
