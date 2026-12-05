"""Genome-wide and omics plots: volcano and Manhattan."""
import re

import numpy as np

from ._common import as_float, place_labels, same_length

NEG_LOG10_P = "−log₁₀ P"


def _neglog10(p, name="pvalues"):
    p = as_float(name, p)
    if np.any(~np.isfinite(p)) or np.any(p <= 0) or np.any(p > 1):
        raise ValueError(f"{name} must lie in (0, 1]")
    return -np.log10(p)


def volcano_plot(ax, log2fc, pvalues, *, labels=None, fc_threshold=1.0, p_threshold=0.05,
                 label_top=10, up_color="#D55E00", down_color="#0072B2", ns_color="0.75",
                 up_label="Up", down_label="Down", ns_label="Not significant",
                 point_size=6, legend=True, p_label=None):
    """Fold change against significance, one point per feature.

    A feature is called up or down when ``|log2fc| >= fc_threshold`` and
    ``p < p_threshold``. Pass adjusted P values (and set ``p_label``, for example
    "−log₁₀ FDR") when the calls should control the false discovery rate. The
    ``label_top`` called features with the smallest P are named when ``labels`` is given;
    labels that would collide are left out and returned. Returns ``{"up", "down",
    "labelled", "skipped"}``. Lay the figure out before calling, so labels keep their room.
    """
    fc = as_float("log2fc", log2fc)
    y = _neglog10(pvalues)
    p = np.asarray(pvalues, dtype=float)
    same_length(log2fc=fc, pvalues=y)
    up = (fc >= fc_threshold) & (p < p_threshold)
    down = (fc <= -fc_threshold) & (p < p_threshold)
    ns = ~(up | down)
    big = len(fc) > 3000
    for m, c, lab in ((ns, ns_color, ns_label), (down, down_color, f"{down_label} ({down.sum()})"),
                      (up, up_color, f"{up_label} ({up.sum()})")):
        ax.scatter(fc[m], y[m], s=point_size, color=c, linewidths=0, alpha=0.85,
                   label=lab, rasterized=big, zorder=2 if m is ns else 3)
    ax.axhline(-np.log10(p_threshold), color="0.4", lw=0.5, ls="--", zorder=1)
    for v in (-fc_threshold, fc_threshold):
        ax.axvline(v, color="0.4", lw=0.5, ls="--", zorder=1)
    lim = max(np.abs(fc).max() * 1.08, fc_threshold * 1.5)
    ax.set_xlim(-lim, lim)
    ax.set_ylim(0, y.max() * 1.1)
    ax.set_xlabel("log₂ fold change")
    ax.set_ylabel(p_label or NEG_LOG10_P)
    if legend:
        ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, frameon=False,
                  handletextpad=0.2, columnspacing=0.8, borderaxespad=0.2, markerscale=1.5)
    placed, skipped = [], []
    if labels is not None and label_top:
        labels = np.asarray(labels)
        same_length(log2fc=fc, labels=labels)
        called = np.flatnonzero(up | down)
        pick = called[np.argsort(p[called], kind="mergesort")][:label_top]
        placed, skipped = place_labels(ax, fc[pick], y[pick], labels[pick])
    return {"up": int(up.sum()), "down": int(down.sum()),
            "labelled": [t.get_text() for t in placed], "skipped": skipped}


def _chrom_key(c):
    s = re.sub(r"^chr", "", str(c), flags=re.I)
    if s.isdigit():
        return (0, int(s), "")
    special = {"X": 1, "Y": 2, "XY": 3, "M": 4, "MT": 4}
    return (1, special.get(s.upper(), 9), s)


def _chrom_name(c):
    return re.sub(r"^chr", "", str(c), flags=re.I)


def manhattan_plot(ax, chromosomes, positions, pvalues, *, threshold=5e-8, suggestive=1e-5,
                   colors=("#0072B2", "#8FB8DE"), point_size=3, labels=None, label_top=0,
                   gap=0.01):
    """-log10 P along the genome, chromosomes in natural order (1-22, X, Y, MT).

    Lines mark genome-wide significance (``threshold``, 5e-8 by default) and a
    suggestive level; set either to ``None`` to leave it out. Chromosome names that would
    overlap are thinned out. With ``labels`` and ``label_top``, the lead variant of up to
    ``label_top`` chromosomes that pass ``threshold`` is named. Returns the x position of
    each chromosome's centre.
    """
    chrom = np.asarray([_chrom_name(c) for c in chromosomes])
    pos = as_float("positions", positions)
    y = _neglog10(pvalues)
    same_length(chromosomes=chrom, positions=pos, pvalues=y)
    order = sorted(set(chrom.tolist()), key=_chrom_key)
    spans = {c: float(pos[chrom == c].max()) for c in order}
    total = sum(spans.values())
    offset, centres, x = 0.0, {}, np.empty(len(pos))
    for c in order:
        m = chrom == c
        x[m] = pos[m] + offset
        centres[c] = offset + spans[c] / 2
        offset += spans[c] + gap * total
    big = len(pos) > 3000
    for i, c in enumerate(order):
        m = chrom == c
        ax.scatter(x[m], y[m], s=point_size, color=colors[i % len(colors)], linewidths=0,
                   rasterized=big, zorder=2)
    if suggestive:
        ax.axhline(-np.log10(suggestive), color="0.5", lw=0.5, ls=":", zorder=1)
    if threshold:
        ax.axhline(-np.log10(threshold), color="#D55E00", lw=0.6, ls="--", zorder=1)
    top = max(float(y.max()), -np.log10(threshold) if threshold else 0.0)
    ax.set_ylim(0, top * 1.1)
    ax.set_xlim(-gap * total, offset)
    ax.set_xticks([centres[c] for c in order], order)
    ax.tick_params(axis="x", length=0)
    ax.set_xlabel("Chromosome")
    ax.set_ylabel(NEG_LOG10_P)
    # thin out chromosome names that would collide (keep the first, then every free slot)
    fig = ax.figure
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    last = None
    for lab in ax.get_xticklabels():
        bb = lab.get_window_extent(renderer)
        if last is not None and bb.x0 < last.x1 + 1.5 * fig.dpi / 72:
            lab.set_visible(False)
        else:
            last = bb
    if labels is not None and label_top and threshold:
        labels = np.asarray(labels)
        same_length(chromosomes=chrom, labels=labels)
        leads = []
        for c in order:
            m = np.flatnonzero((chrom == c) & (y >= -np.log10(threshold)))
            if len(m):
                leads.append(m[np.argmax(y[m])])
        leads = sorted(leads, key=lambda k: -y[k])[:label_top]
        place_labels(ax, x[leads], y[leads], labels[leads])
    return centres
