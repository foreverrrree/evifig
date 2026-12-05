# Changelog

## 0.6.0 (2026-12-05)

- Renamed from PubFigure to EviFig. The PyPI name `pubfigure` belongs to an unrelated project that
  also installs a top-level `pubfigure` module, so the two could not be installed side by side.
  Install with `pip install evifig` and write `import evifig`; the command is `evifig`, the
  default output folder is `evifig-paper/`, the project folder is `.evifig/`, and
  `source_manifest.json` records `evifig_version`. The skill moved to `skills/evifig/`.
- Published on PyPI as `evifig`. `.github/workflows/publish.yml` builds the sdist and wheel when a
  GitHub release is published and uploads them through trusted publishing, so no API token is
  stored in the repository.
- 24 new plot functions in `evifig.plots`:
  - groups: `mean_error_plot`, `violin_plot`, `paired_plot`, `histogram_plot`, `spaghetti_plot`,
    `grouped_bar_plot`, `stacked_bar_plot`;
  - association: `correlation_plot`, `bland_altman_plot`;
  - time to event: `number_at_risk_table`, `cumulative_incidence_plot` (Aalen–Johansen, with
    `cumulative_incidence` for the numbers);
  - oncology and omics: `waterfall_plot`, `swimmer_plot`, `volcano_plot`, `manhattan_plot`;
  - prediction: `pr_curve_plot`, `calibration_plot`, `decision_curve_plot`, with `pr_curve`,
    `calibration_table` and `net_benefit`;
  - reviews: `funnel_plot`, `network_plot`, `rob_traffic_light_plot` and `rob_summary_plot`
    (RoB 2, ROBINS-I, the original Cochrane tool and QUADAS-2), `prisma_flow` (PRISMA 2020) and
    `consort_flow` (CONSORT 2010).
- `prisma_flow` and `consort_flow` check that the counts add up before drawing and raise
  `ValueError` listing each box that does not; `strict=False` draws anyway and returns the list.
- `kaplan_meier_plot` takes `ci=True` for a pointwise 95% band (Greenwood, log(−log) scale),
  `censor_marks=True`, `order=` and `legend=`. `km_table` returns the estimate, numbers at risk and
  the interval at each event time. Without `colors=`, grouped curves now use the Okabe-Ito palette
  instead of matplotlib's colour cycle, so existing figures that left `colors` out change colour.
- `heatmap_plot` takes `annotate=True` to write each value in its cell (black or white text by
  cell colour), `fmt=`, `mask=` and `colorbar_label=`.
- Figure contracts accept 19 more `plot` types (`survival` options too); the README lists the
  columns and keys of each. An unknown type now names the ones that exist.
- `evifig.plots.place_labels` places text labels next to points without overlap and reports the
  ones it had to leave out. `mean_interval` and `wilson_interval` compute the intervals the plots
  draw, without SciPy.
- `evifig.styles.OKABE_ITO` holds the seven Okabe-Ito colours.
- README: gallery of 33 figures in five groups, new sections on risk of bias, flow diagrams, funnel
  plots, prediction models and volcano plots, and absolute links so that images and links work on
  the PyPI page. Translations updated.

## 0.5.1 (2026-12-05)

- `audit_final_size` no longer reports tick labels that matplotlib keeps beyond the view limits
  but never draws (40 on an axis that ends at 37.7). Ordinary plots with axes used to fail as
  `clipped` because of them.
- `forest_plot` labels its log axis 1, 1.25, 1.5, 2, 2.5 like `forest_table_plot`, instead of
  10^0 and 2 x 10^0. Contract-built forest panels change the same way.
- `pubfigure.__version__` matches the package version (0.5.0 reported 0.4.0), so
  `source_manifest.json` records the version that made the figure. A test keeps it equal to
  `pyproject.toml`.
- `forest_table_plot` raises its bottom margin when the tick labels and x label would come within
  1 mm of the canvas edge. At 45 mm tall the x label was cut off by up to 0.35 mm, depending on
  the matplotlib version. Figures with room to spare are unchanged.
- The manuscript reader finds the Results section under a Markdown heading (`## Results`,
  `# RESULTS`, `### Results ###`) and stops at `## Discussion` or `## Conclusion`. Before, only a
  plain or underlined heading worked, and a `## Results` manuscript was scanned whole, abstract and
  discussion included.
- README in Korean, Simplified Chinese and Japanese, with a gallery and worked examples.
- `examples/gallery/`: one script per plot type, a multi-panel figure, a protocol schematic, a
  timeline and a final-size audit demo. `examples/gallery/make_images.py` rebuilds `docs/images/`.
- `examples/paper/`: a fictional manuscript with one mistyped confidence limit, to show
  `pubfigure paper` reporting `NOT_FOUND`.
- `tests/test_examples.py` runs every gallery script and the worked example.

## 0.5.0 (2026-12-04)

- `pubfigure.qa.final_size`: final-size audit that scales fonts by the placed width and checks the
  glyph floor, clipping, text collisions, containment in boxes, icon collisions and hue count.
- `pubfigure.plots.schematic`: millimetre canvas, boxes, arrows, panel labels, icons, image panels,
  millimetre-placed insets and unscaled trend sketches.
- `pubfigure.plots.gantt`: timeline with year bands, period ticks in the header and milestones.
- `pubfigure.assets`: licence-checked icon library with per-figure provenance, and SVG rasterising
  through the system librsvg and cairo.
- Apache-2.0 licence, NOTICE and CITATION.cff.

## 0.4.0

Manuscript-to-figure pipeline (see README).
