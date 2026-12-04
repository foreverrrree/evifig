# PubFigure

PubFigure turns an existing biomedical manuscript plus whatever result files are available into
reviewable, reproducible publication figures.

## One-command workflow

```bash
git clone https://github.com/foreverrrree/pubfigure.git
cd pubfigure
pip install -e ".[dev]"

pubfigure doctor
pubfigure paper /path/to/manuscript.docx --journal nature_medicine
```

That is the default workflow. You do **not** need to hand-write YAML.

PubFigure will:

1. read DOCX, PDF, TXT, or Markdown manuscripts;
2. detect the study family (RCT, cohort, systematic review/meta-analysis, NMA, diagnostic);
3. extract explicit RR/OR/HR/MD/SMD/AUC estimates and 95% CIs from Results;
4. discover CSV/TSV/XLSX/JSON result files beside the manuscript;
5. extract tables embedded in DOCX;
6. classify recognizable result schemas;
7. cross-check manuscript effect estimates against structured result rows;
8. generate candidate figure contracts;
9. render recognized figures to PDF, SVG, and PNG;
10. run deterministic QA for fonts, clipping, dimensions, SVG text editability, and PDF integrity;
11. generate a draft figure legend, provenance/source manifests, and a review report.

If no structured result file is available, PubFigure can assemble explicit manuscript-reported
effect estimates into **review-only** figure candidates. These are never treated as authoritative source data.

## Supplying result directories explicitly

```bash
pubfigure paper manuscript.docx \
  --results analysis/ tables/ supplementary_results.xlsx \
  --journal jama \
  --output pubfigure-paper
```

## Supported result patterns

Current automatic renderers recognize:

- forest/effect tables
- Kaplan–Meier-style time/event datasets
- ROC truth/score datasets
- longitudinal estimate tables
- grouped continuous distributions
- heatmaps when supplied through a contract

## Output

```text
pubfigure-paper/
├── REPORT.md
├── summary.json
├── source_manifest.json
├── manuscript_claims.json
├── consistency_report.json
├── result_inventory.json
├── manuscript_text.txt
├── _embedded_tables/
├── _derived/
└── fig_auto_01/
    ├── figure.yaml
    ├── figure_legend.md
    ├── fig_auto_01.pdf
    ├── fig_auto_01.svg
    ├── fig_auto_01.png
    └── qa.json
```

## Trust model

All automatically planned figures are marked `review_required`.

PubFigure does not invent missing data, silently recompute analyses, or assume that every detectable
result belongs in the main manuscript. A numeric manuscript claim is marked `MATCHED` only when its
estimate and available confidence limits match one unique structured source row within tolerance.

## Journal profiles

Included profiles:

- Nature
- Nature Medicine
- JAMA
- NEJM
- generic biomedical

Profiles store verification dates and official source URLs. Where an official page does not provide
numeric production dimensions, PubFigure labels its dimensions as conservative internal defaults rather
than presenting them as journal requirements.

## Advanced contract workflow

Manual contracts remain available for exact control:

```bash
pubfigure new fig2 --journal nature --type systematic_review
pubfigure plan fig2.yaml
pubfigure build fig2.yaml
```

## Schematics, timelines and final-size QA

Grant proposals and protocol papers need concept diagrams and timelines as well as data panels,
and their templates usually shrink every figure to a fixed width. Version 0.5 adds:

- `pubfigure.plots.schematic`: a canvas measured in millimetres, boxes whose text is checked to
  stay inside, arrows, panel labels, small axes placed by millimetre position, and unscaled
  trend sketches for hypotheses (no y values are implied).
- `pubfigure.plots.gantt_plot`: project timelines with year bands, period ticks and milestones.
  Grid lines stay in the header so no stroke crosses bar text.
- `pubfigure.qa.audit_final_size(fig, placed_width_mm=...)`: scales every font by the width the
  figure will be placed at, then checks the glyph floor, clipping, text collisions, text outside
  its box, icons touching text, and the number of hues. `require_final_size` raises on failure.
- `pubfigure.assets.IconLibrary`: icons listed in a manifest with licence, author and source.
  Anything other than CC0, MIT or public domain is refused, and the icons drawn in each figure
  are recorded. SVG files are rasterised with the system librsvg and cairo; no icons are bundled.

```python
from pubfigure.plots import mm_canvas, box, arrow, panel_label
from pubfigure.qa import require_final_size

fig, ax = mm_canvas(180, 40)
panel_label(ax, 0, 39.6, "a", "Measures")
box(ax, 0, 20, 40, 10, "Sputum colour")
arrow(ax, (40.5, 25), (55, 25))
report = require_final_size(fig, placed_width_mm=157)
```

## Development

```bash
pytest -q
```

Core principle:

**truth > statistical correctness > reproducibility > interpretability > visual hierarchy > journal compliance > aesthetics**

## License and citation

PubFigure is released under the Apache License 2.0 (see `LICENSE` and `NOTICE`). If PubFigure helped
you make figures for a paper, please cite it; GitHub's "Cite this repository" button reads
`CITATION.cff`.

## Acknowledgements

The rule of writing a figure contract before plotting, and the habit of checking glyph size and
collisions at final print size, were shaped by
[nature-skills](https://github.com/Yuan1z0825/nature-skills) (Apache-2.0). PubFigure contains no code
from that project.
