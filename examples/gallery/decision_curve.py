"""Decision curve: net benefit of two models against treating all or none. Simulated data."""
import matplotlib.pyplot as plt
import numpy as np

from evifig.export import export_figure
from evifig.journal import load_profile
from evifig.plots import decision_curve_plot
from evifig.qa import require_final_size
from evifig.styles import apply_style, mm_to_inch

colors = apply_style(load_profile("nature"))

# Simulated: same patients as calibration.py, plus a weaker model
rng = np.random.default_rng(73)
lp = rng.normal(-1.2, 1.1, 1500)
predicted = 1 / (1 + np.exp(-lp))
observed = 1 / (1 + np.exp(-(0.8 * lp - 0.15)))
outcome = (rng.random(1500) < observed).astype(int)
weaker = 1 / (1 + np.exp(-(0.5 * lp - 0.6 + rng.normal(0, 0.6, 1500))))

fig, ax = plt.subplots(figsize=(mm_to_inch(89), mm_to_inch(60)))
decision_curve_plot(ax, outcome, {"Full model": predicted, "Simple score": weaker},
                    thresholds=np.linspace(0.02, 0.6, 59),
                    colors=[colors["intervention"], colors["harm"]])
fig.tight_layout()
require_final_size(fig)
export_figure(fig, "output/gallery/decision_curve")
