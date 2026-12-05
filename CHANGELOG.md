# Changelog

## Unreleased

- Renamed from PubFigure to EviFig. The PyPI name `pubfigure` belongs to an unrelated project that
  also installs a top-level `pubfigure` module, so the two could not be installed side by side.
  Install with `pip install evifig` and write `import evifig`; the command is `evifig`, the
  default output folder is `evifig-paper/`, the project folder is `.evifig/`, and
  `source_manifest.json` records `evifig_version`. The skill moved to `skills/evifig/`.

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
