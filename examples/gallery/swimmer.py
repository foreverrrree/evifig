"""Time on treatment per patient with responses, progression and ongoing follow-up. Simulated data."""
import matplotlib.pyplot as plt
import numpy as np

from evifig.export import export_figure
from evifig.journal import load_profile
from evifig.plots import swimmer_plot
from evifig.qa import require_final_size
from evifig.styles import apply_style, mm_to_inch

colors = apply_style(load_profile("nature"))

# Simulated: 14 patients on two dose levels
rng = np.random.default_rng(59)
ids = [f"P{i:02d}" for i in range(1, 15)]
months = np.round(rng.uniform(2, 24, 14), 1)
dose = np.where(np.arange(14) % 2 == 0, "Dose 1", "Dose 2")
responders = [i for i in range(14) if months[i] > 6]
response = (np.array(ids)[responders], np.round(months[responders] * 0.3, 1))
progressed = [i for i in range(14) if i % 3 == 0]
progression = (np.array(ids)[progressed], months[progressed])
ongoing = np.array([i % 3 != 0 and months[i] > 10 for i in range(14)])

fig, ax = plt.subplots(figsize=(mm_to_inch(89), mm_to_inch(75)))
swimmer_plot(ax, ids, months, groups=dose, ongoing=ongoing,
             events={"Response": response, "Progression": progression},
             colors=["#8FB8DE", colors["intervention"]])
ax.set_xlabel("Months on treatment")
fig.tight_layout()
require_final_size(fig)
export_figure(fig, "output/gallery/swimmer")
