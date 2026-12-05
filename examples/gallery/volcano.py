"""Volcano plot with the strongest hits named without overlap. Simulated data."""
import matplotlib.pyplot as plt
import numpy as np

from evifig.export import export_figure
from evifig.journal import load_profile
from evifig.plots import volcano_plot
from evifig.qa import require_final_size
from evifig.styles import apply_style, mm_to_inch

colors = apply_style(load_profile("nature"))

# Simulated: 4,000 features with their own standard errors, 150 truly changed
from math import erfc, sqrt
rng = np.random.default_rng(61)
n = 4000
effect = np.zeros(n)
effect[:150] = rng.choice([-1, 1], 150) * rng.uniform(1.0, 3.0, 150)
se = rng.uniform(0.15, 0.6, n)
log2fc = effect + rng.normal(0, se)
p = np.array([max(erfc(abs(v) / sqrt(2)), 1e-300) for v in log2fc / se])
names = np.array([f"G{i:04d}" for i in range(n)])

fig = plt.figure(figsize=(mm_to_inch(89), mm_to_inch(75)))
ax = fig.add_axes([0.14, 0.13, 0.82, 0.74])  # lay out first so labels keep their room
volcano_plot(ax, log2fc, p, labels=names, fc_threshold=1.0, p_threshold=1e-4, label_top=10,
             up_label="Up", down_label="Down")
require_final_size(fig)
export_figure(fig, "output/gallery/volcano")
