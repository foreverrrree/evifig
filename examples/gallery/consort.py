"""CONSORT 2010 flow diagram for a two-arm trial. Illustrative counts."""
import matplotlib.pyplot as plt
import numpy as np

from evifig.export import export_figure
from evifig.journal import load_profile
from evifig.plots import consort_flow
from evifig.qa import require_final_size
from evifig.styles import apply_style, mm_to_inch

colors = apply_style(load_profile("nature"))

# Illustrative counts; consort_flow checks that they add up before drawing
fig, ax, problems = consort_flow(
    assessed=412,
    excluded={"Not meeting inclusion criteria": 198, "Declined to participate": 64,
              "Other reasons": 10},
    randomized=140,
    arms=[
        {"name": "acupuncture", "allocated": 70, "received": 68,
         "not_received": {"Withdrew before first session": 2},
         "lost": {"Moved away": 3, "Could not be contacted": 2},
         "discontinued": {"Adverse event": 2},
         "analysed": 66, "excluded_analysis": {"Missing primary outcome": 4}},
        {"name": "usual care", "allocated": 70, "received": 70, "not_received": 0,
         "lost": {"Could not be contacted": 4}, "discontinued": 0,
         "analysed": 67, "excluded_analysis": {"Missing primary outcome": 3}},
    ],
)
require_final_size(fig)
export_figure(fig, "output/gallery/consort")
