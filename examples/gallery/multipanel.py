"""Three panels in one double-column figure, labelled a, b, c. Panel a uses
examples/demo/results.csv; panels b and c use simulated data."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from pubfigure.export import export_figure
from pubfigure.journal import load_profile
from pubfigure.plots import forest_plot, kaplan_meier_plot, label_panels, roc_plot
from pubfigure.qa import require_final_size, run_qa
from pubfigure.styles import apply_style, mm_to_inch

profile = load_profile("nature")
colors = apply_style(profile)

# Simulated survival (panel b) and diagnostic scores (panel c)
rng = np.random.default_rng(21)
n = 150
event_time = np.r_[rng.exponential(20, n), rng.exponential(32, n)]
censor_time = rng.uniform(12, 36, 2 * n)
time = np.minimum(event_time, censor_time)
event = (event_time <= censor_time).astype(int)
arm = np.repeat(["Control", "Treatment"], n)
truth = np.r_[np.zeros(200, dtype=int), np.ones(120, dtype=int)]
score = np.r_[rng.normal(0.0, 1.0, 200), rng.normal(1.3, 1.0, 120)]
df = pd.read_csv("examples/demo/results.csv")

fig, (a, b, c) = plt.subplots(1, 3, figsize=(mm_to_inch(183), mm_to_inch(58)),
                              gridspec_kw={"width_ratios": [1.25, 1, 0.8]})

forest_plot(a, df["label"], df["estimate"], df["lower"], df["upper"],
            color=colors["intervention"], xlabel="Risk ratio (95% CI)")
kaplan_meier_plot(b, time, event, groups=arm,
                  colors=[colors["control"], colors["intervention"]])
b.set_xlabel("Months")
roc_plot(c, truth, score, color=colors["intervention"])

label_panels([a, b, c], x=-0.3, fontsize=profile["font"]["panel_label_pt"])
fig.tight_layout()
require_final_size(fig)
outputs = export_figure(fig, "output/gallery/multipanel")
report = run_qa(fig=fig, profile=profile, svg_path=outputs["svg"], pdf_path=outputs["pdf"])
print(report["overall_status"])   # PASS
