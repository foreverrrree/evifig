"""Manhattan plot with genome-wide and suggestive lines. Simulated data."""
import matplotlib.pyplot as plt
import numpy as np

from evifig.export import export_figure
from evifig.journal import load_profile
from evifig.plots import manhattan_plot
from evifig.qa import require_final_size
from evifig.styles import apply_style, mm_to_inch

colors = apply_style(load_profile("nature"))

# Simulated: 22 autosomes, 20,000 variants, three associated loci
rng = np.random.default_rng(67)
sizes = np.linspace(250, 50, 22).astype(int) * 4
chrom = np.repeat(np.arange(1, 23), sizes)
pos = np.concatenate([np.sort(rng.uniform(0, s * 1e5, s)) for s in sizes])
p = rng.uniform(0, 1, len(pos))
for c, centre in ((2, 0.45), (9, 0.6), (16, 0.3)):
    idx = np.flatnonzero(chrom == c)
    mid = idx[int(len(idx) * centre)]
    near = idx[np.abs(idx - mid) < 25]
    p[near] = 10 ** -rng.uniform(4, 11, len(near)) ** (1 - np.abs(near - mid) / 30)
p = np.clip(p, 1e-300, 1)

fig, ax = plt.subplots(figsize=(mm_to_inch(183), mm_to_inch(55)))
fig.subplots_adjust(left=0.06, right=0.99, bottom=0.2, top=0.95)
manhattan_plot(ax, chrom, pos, p)
require_final_size(fig)
export_figure(fig, "output/gallery/manhattan")
