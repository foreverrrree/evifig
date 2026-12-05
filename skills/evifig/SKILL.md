---
name: evifig
description: >
  Design, generate, audit, and package publication-quality scientific figures for
  biomedical and scientific journals. Always define the scientific claim and evidence
  architecture before plotting.
---

# EviFig

A scientific figure is an evidence-bearing component of a manuscript, not decoration.

Priority:

**truth > statistical correctness > reproducibility > interpretability > visual hierarchy > journal compliance > aesthetics**

## Required lifecycle

1. Inspect inputs and identify the exact scientific claim.
2. Create or validate a `figure-contract.yaml`.
3. Critique the contract as a skeptical statistical reviewer.
4. Select a verified journal profile.
5. Render reproducibly.
6. Run deterministic QA.
7. Inspect the rendered figure visually.
8. Revise only when defects are identifiable.
9. Package code, data, figure, legend, QA report, and provenance.

## Hard rules

Never invent missing data or statistics, silently modify analyses, use significance stars as
the dominant message, truncate axes merely to magnify effects, use 3D or rainbow colormaps,
encode critical distinctions only by red vs green, rasterize vector text unnecessarily, or
claim journal compliance without a current sourced profile.

## Plot types

A contract panel's `plot` is one of `forest`, `survival`, `cumulative_incidence`, `roc`,
`longitudinal`, `distribution`, `heatmap`, `mean_error`, `violin`, `paired`, `histogram`,
`spaghetti`, `grouped_bar`, `stacked_bar`, `correlation`, `bland_altman`, `waterfall`, `volcano`,
`manhattan`, `pr_curve`, `calibration`, `decision_curve`, `funnel`, `rob_summary` or `network`.
The README's "Figure contracts" section lists the columns each one needs. Risk-of-bias traffic
lights, swimmer plots and PRISMA or CONSORT diagrams take nested inputs: call
`rob_traffic_light_plot`, `swimmer_plot`, `prisma_flow` or `consort_flow` from Python, and pass
the counts exactly as reported. If a flow diagram raises because the counts do not add up, report
the mismatch to the user instead of changing a number.
