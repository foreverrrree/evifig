---
name: pubfigure
description: >
  Design, generate, audit, and package publication-quality scientific figures for
  biomedical and scientific journals. Always define the scientific claim and evidence
  architecture before plotting.
---

# PubFigure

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
