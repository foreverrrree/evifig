"""Best change in tumour size per patient, coloured by RECIST response. Simulated data."""
import matplotlib.pyplot as plt
import numpy as np

from evifig.export import export_figure
from evifig.journal import load_profile
from evifig.plots import waterfall_plot
from evifig.qa import require_final_size
from evifig.styles import apply_style, mm_to_inch

colors = apply_style(load_profile("nature"))

# Simulated: best percentage change in the sum of target lesions, 40 patients
rng = np.random.default_rng(53)
change = np.clip(rng.normal(-18, 32, 40), -100, 85)
change[:2] = -100
response = np.select([change <= -100, change <= -30, change >= 20], ["CR", "PR", "PD"], "SD")

fig, ax = plt.subplots(figsize=(mm_to_inch(120), mm_to_inch(55)))
waterfall_plot(ax, change, response, order=["CR", "PR", "SD", "PD"])
fig.tight_layout()
require_final_size(fig)
export_figure(fig, "output/gallery/waterfall")
