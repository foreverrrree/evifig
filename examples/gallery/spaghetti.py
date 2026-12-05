"""One line per participant with the arm mean at each visit. Simulated data."""
import matplotlib.pyplot as plt
import numpy as np

from evifig.export import export_figure
from evifig.journal import load_profile
from evifig.plots import spaghetti_plot
from evifig.qa import require_final_size
from evifig.styles import apply_style, mm_to_inch

colors = apply_style(load_profile("nature"))

# Simulated: 12 participants per arm, five visits, some visits missed
rng = np.random.default_rng(41)
weeks = np.array([0, 2, 4, 8, 12])
rows = []
for arm, slope in (("Control", -0.15), ("Exercise", -0.55)):
    for i in range(12):
        start = rng.normal(30, 4)
        for w in weeks:
            if w > 0 and rng.random() < 0.08:
                continue
            rows.append((f"{arm}-{i}", w, start + slope * w + rng.normal(0, 1.5), arm))
subject, week, score, arm = map(np.array, zip(*rows))

fig, ax = plt.subplots(figsize=(mm_to_inch(80), mm_to_inch(60)))
spaghetti_plot(ax, subject, week.astype(float), score.astype(float), groups=arm,
               colors=[colors["control"], colors["intervention"]])
ax.set_xticks(weeks)
ax.set_xlabel("Week")
ax.set_ylabel("Fatigue score")
fig.tight_layout()
require_final_size(fig)
export_figure(fig, "output/gallery/spaghetti")
