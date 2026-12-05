"""Risk-of-bias traffic light for eight trials, RoB 2. Illustrative judgements."""
import matplotlib.pyplot as plt
import numpy as np

from evifig.export import export_figure
from evifig.journal import load_profile
from evifig.plots import rob_traffic_light_plot
from evifig.qa import require_final_size
from evifig.styles import apply_style, mm_to_inch

colors = apply_style(load_profile("nature"))

# Illustrative judgements for eight fictional trials: D1 to D5, then overall
studies = [f"Study {c}" for c in "ABCDEFGH"]
judgements = [
    ["Low", "Low", "Low", "Low", "Low", "Low"],
    ["Low", "Some concerns", "Low", "Low", "Low", "Some concerns"],
    ["Some concerns", "Low", "Low", "Some concerns", "Low", "Some concerns"],
    ["High", "Some concerns", "Low", "Low", "Some concerns", "High"],
    ["Low", "Low", "High", "Low", "Low", "High"],
    ["Low", "Low", "Low", "Some concerns", "Low", "Some concerns"],
    ["Some concerns", "High", "Some concerns", "Low", "Low", "High"],
    ["Low", "Low", "Low", "Low", "Some concerns", "Some concerns"],
]
fig, ax = rob_traffic_light_plot(studies, judgements, tool="rob2")
require_final_size(fig)
export_figure(fig, "output/gallery/rob_traffic_light")
