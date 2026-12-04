"""Forest plot with a results table, drawn from examples/demo/results.csv."""
import pandas as pd

from pubfigure.export import export_figure
from pubfigure.journal import load_profile
from pubfigure.plots import forest_table_plot
from pubfigure.qa import require_final_size
from pubfigure.styles import apply_style, mm_to_inch

apply_style(load_profile("nature"))
df = pd.read_csv("examples/demo/results.csv")  # columns: label, estimate, lower, upper

fig, axes = forest_table_plot(
    df["label"], df["estimate"], df["lower"], df["upper"],
    xlabel="Risk ratio (95% CI)",
    figsize=(mm_to_inch(120), mm_to_inch(45)),
)
require_final_size(fig)  # raises on text below 5 pt, clipping or overlaps
export_figure(fig, "output/gallery/forest_table")  # writes .pdf, .svg and .png
