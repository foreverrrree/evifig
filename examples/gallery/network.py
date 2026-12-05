"""Network of treatment comparisons: line width for trials, node area for participants. Illustrative counts."""
import matplotlib.pyplot as plt
import numpy as np

from evifig.export import export_figure
from evifig.journal import load_profile
from evifig.plots import network_plot
from evifig.qa import require_final_size
from evifig.styles import apply_style, mm_to_inch

colors = apply_style(load_profile("nature"))

# Illustrative network: which treatments were compared directly, and how often
comparisons = [("Placebo", "Drug A"), ("Placebo", "Drug B"), ("Placebo", "Drug C"),
               ("Placebo", "Exercise"), ("Drug A", "Drug B"), ("Drug B", "Drug C"),
               ("Exercise", "Usual care"), ("Placebo", "Usual care")]
trials = [9, 6, 3, 4, 2, 1, 3, 2]
participants = {"Placebo": 3400, "Drug A": 1500, "Drug B": 1300, "Drug C": 420,
                "Exercise": 690, "Usual care": 510}

fig, ax = plt.subplots(figsize=(mm_to_inch(80), mm_to_inch(62)))
network_plot(ax, comparisons, n_studies=trials, sizes=participants, edge_labels=True)
fig.tight_layout()
require_final_size(fig)
export_figure(fig, "output/gallery/network")
