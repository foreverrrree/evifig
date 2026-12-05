"""PRISMA 2020 flow diagram with databases, registers and other sources. Illustrative counts."""
import matplotlib.pyplot as plt
import numpy as np

from evifig.export import export_figure
from evifig.journal import load_profile
from evifig.plots import prisma_flow
from evifig.qa import require_final_size
from evifig.styles import apply_style, mm_to_inch

colors = apply_style(load_profile("nature"))

# Illustrative counts; prisma_flow checks that they add up before drawing
fig, ax, problems = prisma_flow(
    identified={"Databases": 1846, "Registers": 112},
    removed={"Duplicate records removed": 512,
             "Records marked as ineligible by automation tools": 0,
             "Records removed for other reasons": 6},
    screened=1440, excluded_screening=1302,
    sought=138, not_retrieved=4,
    assessed=134,
    excluded_reports={"Not randomised": 41, "Wrong population": 22, "Wrong comparator": 17,
                      "No usable outcome data": 15, "Duplicate publication": 9},
    included_studies=31, included_reports=34,
    other={"identified": {"Websites": 9, "Citation searching": 37},
           "sought": 14, "not_retrieved": 1, "assessed": 13,
           "excluded_reports": {"Not randomised": 6, "Wrong population": 3}},
)
require_final_size(fig)
export_figure(fig, "output/gallery/prisma")
