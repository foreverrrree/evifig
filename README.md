<div align="center">

# EviFig

Publication figures compiled from a biomedical manuscript and its result files,
with each reported estimate traced to a source row.

English | [한국어](https://github.com/foreverrrree/evifig/blob/main/README.ko.md) | [简体中文](https://github.com/foreverrrree/evifig/blob/main/README.zh-CN.md) | [日本語](https://github.com/foreverrrree/evifig/blob/main/README.ja.md)

[![tests](https://github.com/foreverrrree/evifig/actions/workflows/tests.yml/badge.svg)](https://github.com/foreverrrree/evifig/actions/workflows/tests.yml)
[![PyPI](https://img.shields.io/pypi/v/evifig.svg)](https://pypi.org/project/evifig/)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](https://github.com/foreverrrree/evifig/blob/main/LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://github.com/foreverrrree/evifig/blob/main/pyproject.toml)
[![Cite](https://img.shields.io/badge/cite-CITATION.cff-2ea44f.svg)](https://github.com/foreverrrree/evifig/blob/main/CITATION.cff)

</div>

<p align="center">
  <img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/overview.png" width="100%" alt="EviFig pipeline: the manuscript and result files are read, reported estimates are cross-checked against source rows, a figure contract is written, the figure is rendered to PDF, SVG and PNG, QA runs, and everything goes to review.">
</p>

EviFig reads a manuscript (DOCX, PDF, TXT or Markdown) together with the result tables that sit
beside it. It returns figures a co-author or reviewer can check: vector PDF and SVG with editable
text, a YAML contract stating what each panel shows and which file its numbers came from, a QA
report, and a list of the effect estimates in your Results section with the source row each one
matched. It was written for clinical and meta-analytic papers (RCT, cohort, systematic review and
meta-analysis, network meta-analysis, diagnostic accuracy) and for the protocol diagrams and
timelines that grant applications ask for.

It does not run your statistics. When a number in the text cannot be found in your result files,
EviFig reports it and leaves it alone.

The same package has 32 plot functions for the figures clinical papers use most, from Kaplan–Meier
curves with numbers at risk to risk-of-bias plots, funnel plots, calibration and decision curves,
volcano plots, and PRISMA and CONSORT diagrams that refuse to draw counts that do not add up.

The diagram above was drawn with EviFig's own schematic functions
([examples/gallery/overview.py](https://github.com/foreverrrree/evifig/blob/main/examples/gallery/overview.py)) and passed its final-size audit.

## Contents

- [Installation](#installation)
- [Quick start: manuscript to figures](#quick-start-manuscript-to-figures)
- [Gallery](#gallery)
- [Python API examples](#python-api-examples)
- [Figure contracts](#figure-contracts)
- [Journal profiles](#journal-profiles)
- [Trust model](#trust-model)
- [Using EviFig with a coding agent](#using-evifig-with-a-coding-agent)
- [Development](#development)
- [Citation](#citation)

## Installation

```bash
pip install evifig
evifig doctor
```

To work on EviFig itself, install from a clone:

```bash
git clone https://github.com/foreverrrree/evifig.git
cd evifig
pip install -e ".[dev]"
```

EviFig needs Python 3.10 or newer. `evifig doctor` checks the seven runtime dependencies
(matplotlib, numpy, pandas, PyYAML, python-docx, pypdf, openpyxl) and prints `"overall": "PASS"`
when they are all importable.

Icons in schematics are optional. If you use them, SVG files are rasterised with the system
librsvg and cairo libraries (`apt install librsvg2-2` on Debian or Ubuntu, `brew install librsvg`
on macOS). Nothing else needs them.

## Quick start: manuscript to figures

```bash
evifig paper /path/to/manuscript.docx --journal nature_medicine
```

That is the default workflow, and you do not write any YAML for it. EviFig will:

1. read the DOCX, PDF, TXT or Markdown manuscript;
2. detect the study family (RCT, cohort, systematic review or meta-analysis, NMA, diagnostic);
3. pull RR, OR, HR, MD, SMD and AUC estimates with their 95% CIs out of the Results section;
4. find CSV, TSV, XLSX and JSON result files beside the manuscript, and extract tables embedded in a DOCX;
5. classify each table by its column names (forest, survival, ROC, longitudinal, distribution);
6. cross-check every manuscript estimate against the structured rows;
7. write a candidate figure contract per recognised table;
8. render each one to PDF, SVG and PNG;
9. run deterministic QA (font sizes, clipping, dimensions, editable SVG text, PDF integrity);
10. draft a figure legend and write source manifests and a review report.

### Worked example

[`examples/paper/`](https://github.com/foreverrrree/evifig/tree/main/examples/paper) holds a fictional manuscript and one result table. The
manuscript reports three risk ratios. One upper confidence limit was mistyped on purpose: the
text says 2.64, the table says 2.46.

```text
examples/paper/
├── manuscript.md              Results: three RRs with 95% CIs, one mistyped
└── analysis/
    └── subgroup_effects.csv   subgroup, rr, lower, upper
```

```bash
evifig paper examples/paper/manuscript.md --journal nature --output output/paper-demo
```

It prints a summary (shortened here):

```json
{
  "study_type": "systematic_review",
  "claims_detected": 3,
  "result_tables": 1,
  "contracts_created": 1,
  "source_mode": "analysis_tables",
  "consistency": { "matched": 2, "ambiguous": 0, "not_found": 1, "total": 3 },
  "builds": [ { "contract": "output/paper-demo/fig_auto_01/figure.yaml", "status": "rendered" } ]
}
```

`consistency_report.json` lists each estimate found in the text:

| Estimate in the manuscript | Status | Matching source row |
| --- | --- | --- |
| RR 1.54, 95% CI 1.31–1.82 | `MATCHED` | `Overall` (row 0) |
| RR 1.46, 95% CI 1.22–1.75 | `MATCHED` | `Chemotherapy` (row 1) |
| RR 1.72, 95% CI 1.20–2.64 | `NOT_FOUND` | none (the table has 1.20–2.46) |

<p align="center">
  <img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/paper_fig_auto_01.png" width="380" alt="Forest plot generated automatically from subgroup_effects.csv">
</p>

The figure above is `fig_auto_01.png`, drawn from the table rather than from the text, so it shows
the correct 2.46. It comes with a legend draft (`figure_legend.md`) and a QA report (`qa.json`,
all checks `PASS`). Its contract is marked `review_required`.

In CI, add `--strict`. The command then exits with status 2 when any figure fails QA or any
estimate is `NOT_FOUND` or `AMBIGUOUS`:

```bash
evifig paper examples/paper/manuscript.md --journal nature --output output/paper-demo --strict
echo $?    # 2
```

### Pointing EviFig at your result files

```bash
evifig paper manuscript.docx \
  --results analysis/ tables/ supplementary_results.xlsx \
  --journal jama \
  --output evifig-paper
```

Without `--results`, EviFig looks at files beside the manuscript and inside folders named
`analysis`, `analyses`, `results`, `result`, `tables`, `data`, `outputs` or `output`.

### How tables are recognised

Column names are matched case-insensitively, with spaces and hyphens read as underscores
(`CI lower` becomes `ci_lower`). The first rule that fits decides the plot.

| Plot | Required columns | Optional columns |
| --- | --- | --- |
| Forest | estimate, lower, upper | label, weight |
| Survival | time, event | group |
| ROC | truth, score | |
| Longitudinal | time, estimate | lower, upper |
| Distribution | group, value | |

Each role accepts these column names:

| Role | Names |
| --- | --- |
| estimate | `estimate`, `effect`, `rr`, `or`, `hr`, `md`, `smd`, `beta`, `coef`, `coefficient` |
| lower | `lower`, `lcl`, `ci_low`, `ci_lower`, `lower_ci`, `lower95`, `ci_l` |
| upper | `upper`, `ucl`, `ci_high`, `ci_upper`, `upper_ci`, `upper95`, `ci_u` |
| label | `label`, `study`, `studies`, `subgroup`, `outcome`, `variable`, `term`, `comparison` (otherwise the first column) |
| weight | `weight`, `weight_percent`, `weight_pct` |
| time | `time`, `visit`, `week`, `month`, `day`, `followup`, `follow_up` |
| event | `event`, `status`, `death`, `outcome_event` |
| group | `group`, `arm`, `treatment`, `intervention` |
| truth | `truth`, `y_true`, `actual`, `class`, `label_true` |
| score | `score`, `probability`, `risk`, `prediction`, `predicted` |
| value | `value`, `score`, `measurement`, `y` |

Name the estimate column after the measure when you can. A column called `rr`, `or` or `hr` gives a
log axis with the null line at 1, and `md` or `smd` gives a linear axis with the null line at 0. A
generic `estimate` column is drawn as a ratio, so negative mean differences in it will be rejected.

### What the reader extracts from the manuscript

EviFig looks for `RR`, `OR`, `HR`, `MD`, `SMD` or `AUC`, a number, and optionally
`95% CI a–b` (a hyphen, en dash, em dash, `to` or comma between the limits). It reads only the
Results section, which starts at a `Results` heading and stops at `Discussion` or `Conclusion`.
The heading can be a line holding just the word, a Markdown heading such as `## Results`, or a line
underlined with dashes as in [`examples/paper/manuscript.md`](https://github.com/foreverrrree/evifig/blob/main/examples/paper/manuscript.md). If
there is no such heading, the whole text is scanned.

An estimate is `MATCHED` when exactly one row in a column for the same measure has the same
estimate and the same reported limits, each within 0.005 absolute or 0.5% relative. Two or more
such rows give `AMBIGUOUS`; none gives `NOT_FOUND`.

If no result table is recognised, EviFig can still assemble the manuscript's own
estimates into a review-only forest plot (`source_mode: manuscript_claims`). Those figures are never
treated as source data.

### Output

```text
output/paper-demo/
├── REPORT.md                  what was found, matched, rendered
├── summary.json
├── source_manifest.json       manuscript SHA-256, inputs, Python and platform
├── manuscript_claims.json     every estimate with its surrounding sentence
├── consistency_report.json    MATCHED / AMBIGUOUS / NOT_FOUND per estimate
├── result_inventory.json      each table, its detected plot and column mapping
├── manuscript_text.txt
├── _embedded_tables/          tables pulled out of a DOCX (DOCX input only)
├── _derived/                  manuscript-only estimates (fallback mode only)
└── fig_auto_01/
    ├── figure.yaml            the contract, review_status: review_required
    ├── figure_legend.md
    ├── fig_auto_01.pdf
    ├── fig_auto_01.svg
    ├── fig_auto_01.png
    └── qa.json
```

## Gallery

Each image links to the script that drew it. Scripts run from the repository root, write PDF, SVG
and PNG to `output/gallery/`, and pass the final-size audit before they save anything. Panels
marked *simulated* use seeded random data; *illustrative* counts and judgements are made up. Both
show layout only.

### Systematic reviews and meta-analyses

<table>
  <tr>
    <td align="center" width="33%"><a href="https://github.com/foreverrrree/evifig/blob/main/examples/gallery/forest_table.py"><img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/forest_table.png" width="270" alt="Forest plot with table"></a><br><sub>Forest plot with table</sub></td>
    <td align="center" width="33%"><a href="https://github.com/foreverrrree/evifig/blob/main/examples/gallery/funnel.py"><img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/funnel.png" width="270" alt="Funnel plot"></a><br><sub>Contour-enhanced funnel plot (simulated)</sub></td>
    <td align="center" width="33%"><a href="https://github.com/foreverrrree/evifig/blob/main/examples/gallery/network.py"><img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/network.png" width="270" alt="Network plot"></a><br><sub>Network of comparisons (illustrative)</sub></td>
  </tr>
  <tr>
    <td align="center" colspan="3"><a href="https://github.com/foreverrrree/evifig/blob/main/examples/gallery/rob_traffic_light.py"><img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/rob_traffic_light.png" width="560" alt="Risk-of-bias traffic light"></a><br><sub>Risk of bias, RoB 2 traffic light (illustrative)</sub></td>
  </tr>
  <tr>
    <td align="center" colspan="3"><a href="https://github.com/foreverrrree/evifig/blob/main/examples/gallery/rob_summary.py"><img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/rob_summary.png" width="640" alt="Risk-of-bias summary"></a><br><sub>Risk of bias by domain (illustrative)</sub></td>
  </tr>
  <tr>
    <td align="center" colspan="3"><a href="https://github.com/foreverrrree/evifig/blob/main/examples/gallery/prisma.py"><img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/prisma.png" width="820" alt="PRISMA 2020 flow diagram"></a><br><sub>PRISMA 2020 flow diagram (illustrative counts)</sub></td>
  </tr>
</table>

### Trials and cohorts

<table>
  <tr>
    <td align="center" width="33%"><a href="https://github.com/foreverrrree/evifig/blob/main/examples/gallery/kaplan_meier.py"><img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/kaplan_meier.png" width="270" alt="Kaplan–Meier curves"></a><br><sub>Kaplan–Meier curves (simulated)</sub></td>
    <td align="center" width="33%"><a href="https://github.com/foreverrrree/evifig/blob/main/examples/gallery/km_risk_table.py"><img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/km_risk_table.png" width="270" alt="Kaplan–Meier with numbers at risk"></a><br><sub>With 95% bands, censoring and numbers at risk (simulated)</sub></td>
    <td align="center" width="33%"><a href="https://github.com/foreverrrree/evifig/blob/main/examples/gallery/cumulative_incidence.py"><img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/cumulative_incidence.png" width="270" alt="Cumulative incidence"></a><br><sub>Cumulative incidence with a competing event (simulated)</sub></td>
  </tr>
  <tr>
    <td align="center"><a href="https://github.com/foreverrrree/evifig/blob/main/examples/gallery/waterfall.py"><img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/waterfall.png" width="270" alt="Waterfall plot"></a><br><sub>Waterfall plot by RECIST response (simulated)</sub></td>
    <td align="center"><a href="https://github.com/foreverrrree/evifig/blob/main/examples/gallery/swimmer.py"><img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/swimmer.png" width="270" alt="Swimmer plot"></a><br><sub>Swimmer plot (simulated)</sub></td>
    <td align="center"><a href="https://github.com/foreverrrree/evifig/blob/main/examples/gallery/longitudinal.py"><img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/longitudinal.png" width="270" alt="Longitudinal estimates"></a><br><sub>Means with 95% CI over time (simulated)</sub></td>
  </tr>
  <tr>
    <td align="center" colspan="3"><a href="https://github.com/foreverrrree/evifig/blob/main/examples/gallery/consort.py"><img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/consort.png" width="640" alt="CONSORT 2010 flow diagram"></a><br><sub>CONSORT 2010 flow diagram (illustrative counts)</sub></td>
  </tr>
</table>

### Continuous and categorical outcomes

<table>
  <tr>
    <td align="center" width="33%"><a href="https://github.com/foreverrrree/evifig/blob/main/examples/gallery/mean_error.py"><img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/mean_error.png" width="270" alt="Dot plot with mean and CI"></a><br><sub>Every observation, mean and 95% CI (simulated)</sub></td>
    <td align="center" width="33%"><a href="https://github.com/foreverrrree/evifig/blob/main/examples/gallery/distribution.py"><img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/distribution.png" width="270" alt="Distribution plot"></a><br><sub>Every observation plus box plot (simulated)</sub></td>
    <td align="center" width="33%"><a href="https://github.com/foreverrrree/evifig/blob/main/examples/gallery/violin.py"><img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/violin.png" width="270" alt="Violin plot"></a><br><sub>Violins with median and quartiles (simulated)</sub></td>
  </tr>
  <tr>
    <td align="center"><a href="https://github.com/foreverrrree/evifig/blob/main/examples/gallery/paired.py"><img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/paired.png" width="270" alt="Paired plot"></a><br><sub>Paired measurements (simulated)</sub></td>
    <td align="center"><a href="https://github.com/foreverrrree/evifig/blob/main/examples/gallery/spaghetti.py"><img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/spaghetti.png" width="270" alt="Spaghetti plot"></a><br><sub>Individual trajectories and arm means (simulated)</sub></td>
    <td align="center"><a href="https://github.com/foreverrrree/evifig/blob/main/examples/gallery/histogram.py"><img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/histogram.png" width="270" alt="Histogram"></a><br><sub>Overlaid histograms (simulated)</sub></td>
  </tr>
  <tr>
    <td align="center"><a href="https://github.com/foreverrrree/evifig/blob/main/examples/gallery/grouped_bar.py"><img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/grouped_bar.png" width="270" alt="Grouped bar chart"></a><br><sub>Percentages with Wilson 95% CIs (simulated)</sub></td>
    <td align="center" colspan="2"><a href="https://github.com/foreverrrree/evifig/blob/main/examples/gallery/stacked_bar.py"><img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/stacked_bar.png" width="560" alt="Stacked bar chart"></a><br><sub>Likert responses, 100% stacked (simulated)</sub></td>
  </tr>
</table>

### Agreement, prediction and omics

<table>
  <tr>
    <td align="center" width="33%"><a href="https://github.com/foreverrrree/evifig/blob/main/examples/gallery/correlation.py"><img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/correlation.png" width="270" alt="Correlation plot"></a><br><sub>Correlation with least-squares line (simulated)</sub></td>
    <td align="center" width="33%"><a href="https://github.com/foreverrrree/evifig/blob/main/examples/gallery/bland_altman.py"><img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/bland_altman.png" width="270" alt="Bland–Altman plot"></a><br><sub>Bland–Altman agreement (simulated)</sub></td>
    <td align="center" width="33%"><a href="https://github.com/foreverrrree/evifig/blob/main/examples/gallery/heatmap.py"><img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/heatmap.png" width="270" alt="Correlation heatmap"></a><br><sub>Correlation heatmap with values (simulated)</sub></td>
  </tr>
  <tr>
    <td align="center"><a href="https://github.com/foreverrrree/evifig/blob/main/examples/gallery/roc.py"><img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/roc.png" width="270" alt="ROC curve"></a><br><sub>ROC curve (simulated)</sub></td>
    <td align="center"><a href="https://github.com/foreverrrree/evifig/blob/main/examples/gallery/pr_curve.py"><img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/pr_curve.png" width="270" alt="Precision–recall curve"></a><br><sub>Precision–recall curves (simulated)</sub></td>
    <td align="center"><a href="https://github.com/foreverrrree/evifig/blob/main/examples/gallery/calibration.py"><img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/calibration.png" width="270" alt="Calibration plot"></a><br><sub>Calibration by risk decile (simulated)</sub></td>
  </tr>
  <tr>
    <td align="center"><a href="https://github.com/foreverrrree/evifig/blob/main/examples/gallery/decision_curve.py"><img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/decision_curve.png" width="270" alt="Decision curve"></a><br><sub>Decision curve analysis (simulated)</sub></td>
    <td align="center"><a href="https://github.com/foreverrrree/evifig/blob/main/examples/gallery/volcano.py"><img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/volcano.png" width="270" alt="Volcano plot"></a><br><sub>Volcano plot with named hits (simulated)</sub></td>
    <td></td>
  </tr>
  <tr>
    <td align="center" colspan="3"><a href="https://github.com/foreverrrree/evifig/blob/main/examples/gallery/manhattan.py"><img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/manhattan.png" width="820" alt="Manhattan plot"></a><br><sub>Manhattan plot (simulated)</sub></td>
  </tr>
</table>

### Multi-panel figures and diagrams

<table>
  <tr>
    <td align="center" colspan="3"><a href="https://github.com/foreverrrree/evifig/blob/main/examples/gallery/multipanel.py"><img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/multipanel.png" width="820" alt="Three-panel figure"></a><br><sub>Double-column figure with panels a to c (b and c simulated)</sub></td>
  </tr>
  <tr>
    <td align="center" colspan="3"><a href="https://github.com/foreverrrree/evifig/blob/main/examples/gallery/schematic.py"><img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/schematic.png" width="820" alt="Protocol schematic"></a><br><sub>Protocol schematic in millimetres</sub></td>
  </tr>
  <tr>
    <td align="center" colspan="3"><a href="https://github.com/foreverrrree/evifig/blob/main/examples/gallery/gantt.py"><img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/gantt.png" width="640" alt="Project timeline"></a><br><sub>Project timeline</sub></td>
  </tr>
</table>

## Python API examples

Every example starts the same way: load a journal profile and apply it. That sets the font size,
line widths and colours, and keeps text as text in PDF and SVG.

```python
from evifig.journal import load_profile
from evifig.styles import apply_style, mm_to_inch

colors = apply_style(load_profile("nature"))   # returns the semantic palette
```

### Forest plot with a results table

The data are [`examples/demo/results.csv`](https://github.com/foreverrrree/evifig/blob/main/examples/demo/results.csv), a four-column table
(`label`, `estimate`, `lower`, `upper`). This is the whole script.

```python
import pandas as pd

from evifig.export import export_figure
from evifig.journal import load_profile
from evifig.plots import forest_table_plot
from evifig.qa import require_final_size
from evifig.styles import apply_style, mm_to_inch

apply_style(load_profile("nature"))
df = pd.read_csv("examples/demo/results.csv")  # columns: label, estimate, lower, upper

fig, axes = forest_table_plot(
    df["label"], df["estimate"], df["lower"], df["upper"],
    xlabel="Risk ratio (95% CI)",
    figsize=(mm_to_inch(120), mm_to_inch(45)),
)
require_final_size(fig)  # raises on text below 5 pt, clipping or overlaps
export_figure(fig, "output/gallery/forest_table")  # writes .pdf, .svg and .png
```

<img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/forest_table.png" width="560" alt="Forest plot with table">

`forest_table_plot` validates its input before drawing: every row must satisfy
lower ≤ estimate ≤ upper, values must be finite, and ratio measures must be positive. Pass
`weights=` to add a weight column, or `ratio=False, null=0` for mean differences.

### Kaplan–Meier curves with numbers at risk

`time`, `event` (1 for an event, 0 for censoring) and `arm` are arrays of equal length.

```python
fig, (ax, ax_risk) = plt.subplots(2, 1, sharex=True, figsize=(mm_to_inch(89), mm_to_inch(80)),
                                  gridspec_kw={"height_ratios": [4, 1]})
pal = [colors["control"], colors["intervention"]]
kaplan_meier_plot(ax, time, event, groups=arm, colors=pal, ci=True, censor_marks=True)
ax.set_xticks(range(0, 37, 6))
ax.set_xlabel("Months since randomization")
ax.tick_params(axis="x", labelbottom=True)
number_at_risk_table(ax_risk, time, arm, colors=pal)
```

<img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/km_risk_table.png" width="420" alt="Kaplan–Meier curves with numbers at risk">

`ci=True` shades the pointwise 95% band (Greenwood variance on the log(−log) scale, which keeps it
between 0 and 1), `censor_marks=True` ticks each censoring time, and `number_at_risk_table` counts
who is still at risk at each x tick of the curves above it. When another event, often death, stops
the one you study from happening, 1 − KM overstates the incidence. Use `cumulative_incidence_plot`
then: it takes event codes 0 (censored), 1, 2 and draws the Aalen–Johansen estimate.
Full scripts: [`kaplan_meier.py`](https://github.com/foreverrrree/evifig/blob/main/examples/gallery/kaplan_meier.py),
[`km_risk_table.py`](https://github.com/foreverrrree/evifig/blob/main/examples/gallery/km_risk_table.py),
[`cumulative_incidence.py`](https://github.com/foreverrrree/evifig/blob/main/examples/gallery/cumulative_incidence.py).

### ROC curve

```python
ax, auc = roc_plot(ax, truth, score, color=colors["intervention"])   # truth is 0 or 1
```

<img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/roc.png" width="280" alt="ROC curve">

`roc_plot` returns the axes and the trapezoidal AUC, and writes the AUC into the legend.
Full script: [`examples/gallery/roc.py`](https://github.com/foreverrrree/evifig/blob/main/examples/gallery/roc.py).

### Estimates over time

```python
weeks = np.array([0, 2, 4, 8, 12])
for name, slope, color in [("Control", -0.15, colors["control"]),
                           ("Treatment", -0.45, colors["intervention"])]:
    ...  # simulate 60 participants, then the mean and 95% CI half-width at each visit
    longitudinal_plot(ax, weeks, mean, mean - half, mean + half, label=name, color=color)

ax.set(xlabel="Week", ylabel="Symptom score, mean (95% CI)", xticks=weeks)
ax.legend(frameon=False)
```

<img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/longitudinal.png" width="420" alt="Longitudinal estimates">

Full script: [`examples/gallery/longitudinal.py`](https://github.com/foreverrrree/evifig/blob/main/examples/gallery/longitudinal.py).

### Distributions

Every observation is drawn on top of the box plot, so readers see the sample size and the spread
rather than a bar and an error whisker.

```python
distribution_plot(ax, groups, values,
                  colors=[colors["control"], colors["intervention_secondary"], colors["intervention"]])
ax.set_ylabel("Biomarker level (arbitrary units)")
```

<img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/distribution.png" width="340" alt="Distribution plot">

Full script: [`examples/gallery/distribution.py`](https://github.com/foreverrrree/evifig/blob/main/examples/gallery/distribution.py).

### Heatmap

Fix `vmin` and `vmax` for correlations, so that white means zero. `annotate=True` writes each value
in its cell, in black or white depending on the cell colour, and `mask` hides the repeated triangle.

```python
upper = np.triu(np.ones_like(corr, dtype=bool), k=1)
heatmap_plot(ax, corr, row_labels=names, col_labels=names, cmap="RdBu_r", vmin=-1, vmax=1,
             annotate=True, mask=upper, colorbar_label="Pearson r")
```

<img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/heatmap.png" width="380" alt="Correlation heatmap">

Full script: [`examples/gallery/heatmap.py`](https://github.com/foreverrrree/evifig/blob/main/examples/gallery/heatmap.py).

### Risk of bias

```python
studies = ["Study A", "Study B", "Study C"]
judgements = [                 # D1 to D5, then overall
    ["Low", "Low", "Low", "Low", "Low", "Low"],
    ["Low", "Some concerns", "Low", "Low", "Low", "Some concerns"],
    ["High", "Some concerns", "Low", "Low", "Some concerns", "High"],
]
fig, ax = rob_traffic_light_plot(studies, judgements, tool="rob2")

fig2, ax2 = plt.subplots(figsize=(mm_to_inch(150), mm_to_inch(50)))
rob_summary_plot(ax2, judgements, tool="rob2")
```

<img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/rob_traffic_light.png" width="560" alt="Risk-of-bias traffic light">

`tool` is `"rob2"`, `"robins-i"`, `"rob1"` (the original Cochrane tool) or `"quadas2"`. It fixes
the domain names and the judgements allowed, so a ROBINS-I word such as "Serious" in a RoB 2 table
raises an error instead of being drawn. Case does not matter. Every circle carries a symbol (+, −,
×, !, ?) as well as a colour, so the plot still reads in greyscale. The traffic light is laid out
in millimetres and sizes itself to the study names; with the domain key on the right it is 119 mm
wide for the eight trials in the gallery. `rob_summary_plot` takes the same table, and `weights=`
weights each study, for example by its meta-analysis weight.

### PRISMA and CONSORT diagrams that check their numbers

```python
fig, ax, problems = prisma_flow(
    identified={"Databases": 1846, "Registers": 112},
    removed={"Duplicate records removed": 512,
             "Records marked as ineligible by automation tools": 0,
             "Records removed for other reasons": 6},
    screened=1440, excluded_screening=1302,
    sought=138, not_retrieved=4,
    assessed=134,
    excluded_reports={"Not randomised": 41, "Wrong population": 22, "Wrong comparator": 17,
                      "No usable outcome data": 15, "Duplicate publication": 9},
    included_studies=31, included_reports=34,
    other={"identified": {"Websites": 9, "Citation searching": 37},
           "sought": 14, "not_retrieved": 1, "assessed": 13,
           "excluded_reports": {"Not randomised": 6, "Wrong population": 3}},
)
```

<img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/prisma.png" width="100%" alt="PRISMA 2020 flow diagram">

Before drawing, `prisma_flow` checks that records identified minus records removed equals records
screened, and so on down to the reports of included studies. Type 1,441 for records screened and
the next box stops adding up too, so you get this instead of a figure:

```text
ValueError: flow diagram counts do not add up:
  records screened: 1,441 but 1,440 expected
  reports sought for retrieval: 138 but 139 expected
```

`strict=False` draws the diagram anyway and returns the problems. Boxes take their size from their
text, and long lines wrap until the diagram fits `max_width_mm` (183 mm by default). `consort_flow`
does the same for a randomised trial: assessed minus excluded must equal randomised, the arms must
add up to the number randomised, and in each arm analysed plus excluded from analysis must equal
allocated. Full scripts: [`prisma.py`](https://github.com/foreverrrree/evifig/blob/main/examples/gallery/prisma.py),
[`consort.py`](https://github.com/foreverrrree/evifig/blob/main/examples/gallery/consort.py).

### Funnel plot

```python
funnel_plot(ax, rr, se, ratio=True, contours=True, xlabel="Risk ratio")
```

<img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/funnel.png" width="400" alt="Funnel plot">

For ratio measures give the estimates on their own scale and the standard errors of the log ratio,
as meta-analysis software reports them. Pass `pooled=` with the estimate from your meta-analysis.
Without it, the inverse-variance fixed-effect estimate is used and returned with
`pooled_source`, so the legend can say what the triangle is centred on. `contours=True` shades
where a single study would reach P < 0.10, 0.05 and 0.01.

### Prediction models

```python
calibration_plot(ax1, outcome, predicted, bins=10)
decision_curve_plot(ax2, outcome, {"Full model": predicted, "Simple score": weaker})
pr_curve_plot(ax3, truth, {"Model A": score_a, "Model B": score_b})
```

<img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/calibration.png" width="300" alt="Calibration plot"> <img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/decision_curve.png" width="420" alt="Decision curve">

The calibration plot groups patients by risk decile and shows the observed proportion with a
Wilson 95% interval; the grey strip is the spread of predicted risks, and the Brier score is
printed on the plot. The decision curve shows net benefit, TP/n − FP/n × pt/(1 − pt), against
treating everyone and treating no one. Average precision uses the scikit-learn definition, and a
test checks that the two agree when scores are tied.

### Volcano plot with labels that do not collide

```python
fig = plt.figure(figsize=(mm_to_inch(89), mm_to_inch(75)))
ax = fig.add_axes([0.14, 0.13, 0.82, 0.74])       # lay out first, then label
out = volcano_plot(ax, log2fc, p, labels=names, fc_threshold=1.0, p_threshold=1e-4,
                   label_top=10)
print(out["up"], out["down"], out["skipped"])     # skipped: labels with no free spot
```

<img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/volcano.png" width="400" alt="Volcano plot">

Each label goes to the first free spot around its point. A label with no room is left out and
listed in `skipped`, never drawn over another one. Fix the layout before calling, because moving
the axes afterwards changes the spacing. `manhattan_plot` orders chromosomes 1 to 22, X, Y, MT
whether they are written `chr10` or `10`, and hides chromosome names that would overlap.

The other plots in the gallery (dot plots of means, paired lines, violins, histograms, spaghetti
plots, grouped and stacked bars, correlation, Bland–Altman, waterfall, swimmer, network) take an
`ax` first and data arrays after, like the ones above. Each gallery script is a complete program.

### Multi-panel figure

Panels are ordinary matplotlib axes. `label_panels` adds bold a, b, c at the profile's panel-label
size, and `run_qa` checks the exported files against the profile.

```python
profile = load_profile("nature")
colors = apply_style(profile)
fig, (a, b, c) = plt.subplots(1, 3, figsize=(mm_to_inch(183), mm_to_inch(58)),
                              gridspec_kw={"width_ratios": [1.25, 1, 0.8]})

forest_plot(a, df["label"], df["estimate"], df["lower"], df["upper"],
            color=colors["intervention"], xlabel="Risk ratio (95% CI)")
kaplan_meier_plot(b, time, event, groups=arm,
                  colors=[colors["control"], colors["intervention"]])
roc_plot(c, truth, score, color=colors["intervention"])

label_panels([a, b, c], x=-0.3, fontsize=profile["font"]["panel_label_pt"])
fig.tight_layout()
require_final_size(fig)
outputs = export_figure(fig, "output/gallery/multipanel")
report = run_qa(fig=fig, profile=profile, svg_path=outputs["svg"], pdf_path=outputs["pdf"])
print(report["overall_status"])   # PASS
```

<img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/multipanel.png" width="100%" alt="Three-panel figure">

Full script: [`examples/gallery/multipanel.py`](https://github.com/foreverrrree/evifig/blob/main/examples/gallery/multipanel.py).

### Protocol schematic, checked at the width it will be printed

Grant templates often shrink a 180 mm figure to fit a 157 mm text column, and every font shrinks
with it. `mm_canvas` gives you an axes whose units are millimetres of the final figure, and
`require_final_size(fig, placed_width_mm=157)` checks text sizes after that scaling.

```python
fig, ax = mm_canvas(180, 52)

panel_label(ax, 0, 51.5, "a", "Design")
box(ax, 2, 22, 30, 12, "Eligible adults\nwith condition X")
arrow(ax, (32.5, 28), (40, 28))
box(ax, 40.5, 22, 24, 12, "Randomization\n1:1", weight="bold")
arrow(ax, (65, 30), (73, 38))
arrow(ax, (65, 26), (73, 18))
box(ax, 73.5, 33, 30, 10, "Intervention\n12 weeks", fill="#E8F1F8", edge=blue)
box(ax, 73.5, 13, 30, 10, "Usual care\n12 weeks", fill="#F1F2F4", edge=grey)
arrow(ax, (104, 38), (112, 30))
arrow(ax, (104, 18), (112, 26))
box(ax, 112.5, 22, 24, 12, "Primary endpoint\nat week 12")

panel_label(ax, 142, 51.5, "b", "Hypothesis")
sub = inset_mm(fig, ax, 144, 10, 16, 30)          # a real axes placed in millimetres
mini_trend(sub, [0, 4, 8, 12],
           [{"y": [1.0, 0.95, 0.9, 0.88], "color": grey, "label": "Usual care",
             "label_xy": (13, 0.88)},
            {"y": [1.0, 0.8, 0.62, 0.5], "color": blue, "label": "Intervention",
             "label_xy": (13, 0.5), "weight": "bold"}],
           xticklabels=["0", "4", "8", "12"], label_size=6, tick_size=6)
sub.set_xlabel("Week", fontsize=6, labelpad=1)

report = require_final_size(fig, placed_width_mm=157)
print(report["status"], report["min_effective_pt"], "pt at 157 mm")   # PASS 5.23 pt at 157 mm
```

<img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/schematic.png" width="100%" alt="Protocol schematic">

`box` remembers the text it holds, so the audit fails if a label spills out of its box.
`mini_trend` draws a hypothesis sketch with no y scale, so it implies no values.
Full script: [`examples/gallery/schematic.py`](https://github.com/foreverrrree/evifig/blob/main/examples/gallery/schematic.py).

### Project timeline

```python
tasks = [
    {"name": "Protocol and ethics", "start": 0, "end": 1, "color": colors["neutral"], "text": "IRB"},
    {"name": "Recruitment", "start": 1, "end": 4, "color": colors["intervention"], "text": "Enrolment"},
    {"name": "Follow-up", "start": 2, "end": 5, "color": colors["intervention_secondary"]},
    {"name": "Analysis", "start": 4, "end": 6, "color": colors["benefit"], "text": "SAP locked"},
    {"name": "Reporting", "start": 5, "end": 6, "color": "#E6E6E6", "text": "Paper"},
]
fig, ax = plt.subplots(figsize=(mm_to_inch(150), mm_to_inch(42)))
gantt_plot(ax, tasks, n_periods=6, groups=["Year 1", "Year 2", "Year 3"],
           milestones=[(1, "Approval"), (4, "Last visit"), (6, "Final report")])
```

<img src="https://raw.githubusercontent.com/foreverrrree/evifig/main/docs/images/gantt.png" width="100%" alt="Project timeline">

Periods here are half-years. Grid lines stay in the header so no stroke crosses bar text, and text
on a bar turns white only when white passes a 4.5:1 contrast check against the bar colour.
Full script: [`examples/gallery/gantt.py`](https://github.com/foreverrrree/evifig/blob/main/examples/gallery/gantt.py).

### What the final-size audit reports

[`examples/gallery/final_size_qa.py`](https://github.com/foreverrrree/evifig/blob/main/examples/gallery/final_size_qa.py) builds a figure with two
problems: 5.5 pt text that will be printed at 157 mm, and a label too long for its box.

```python
fig, ax = mm_canvas(180, 30)
box(ax, 2, 8, 40, 14, "Recruitment and consent", size=5.5)
box(ax, 50, 8, 12, 14, "Follow-up visits", size=6)

for width in (180, 157):
    report = audit_final_size(fig, placed_width_mm=width)
    ...
```

```text
180 mm: FAIL smallest text 5.5 pt
    outside_box | Follow-up visits |
157 mm: FAIL smallest text 4.8 pt
    glyph_floor | Recruitment and consent | 4.8
    outside_box | Follow-up visits |
```

The overflowing label fails at any width. The 5.5 pt label passes at 180 mm and fails at 157 mm,
where it prints at 4.8 pt. The audit also checks clipping at the figure edge, overlapping text,
icons touching text, and warns when a figure uses more than six distinct hues.

### Function reference

| Module | Functions |
| --- | --- |
| `evifig.plots`, effects and reviews | `forest_plot`, `forest_table_plot`, `funnel_plot`, `network_plot`, `rob_traffic_light_plot`, `rob_summary_plot`, `prisma_flow`, `consort_flow` |
| `evifig.plots`, time to event | `kaplan_meier_plot`, `number_at_risk_table`, `cumulative_incidence_plot`, `km_table`, `cumulative_incidence` |
| `evifig.plots`, groups | `mean_error_plot`, `distribution_plot`, `violin_plot`, `paired_plot`, `histogram_plot`, `longitudinal_plot`, `spaghetti_plot`, `grouped_bar_plot`, `stacked_bar_plot` |
| `evifig.plots`, association | `correlation_plot`, `bland_altman_plot`, `heatmap_plot` |
| `evifig.plots`, diagnosis and prediction | `roc_plot`, `pr_curve_plot`, `calibration_plot`, `decision_curve_plot`, `pr_curve`, `calibration_table`, `net_benefit` |
| `evifig.plots`, oncology and omics | `waterfall_plot`, `swimmer_plot`, `volcano_plot`, `manhattan_plot` |
| `evifig.plots`, layout | `label_panels`, `place_labels`, `gantt_plot`, `mean_interval`, `wilson_interval` |
| `evifig.plots`, schematic | `mm_canvas`, `box`, `arrow`, `panel_label`, `icon`, `image_panel`, `inset_mm`, `mini_trend` |
| `evifig.qa` | `run_qa` (font floor, clipping, height, editable SVG text, PDF), `audit_final_size`, `require_final_size` |
| `evifig.journal` | `load_profile("nature" \| "nature_medicine" \| "jama" \| "nejm" \| "generic_biomedical")` |
| `evifig.styles` | `apply_style`, `mm_to_inch`, `SEMANTIC_COLORS` |
| `evifig.export` | `export_figure(fig, stem)` writes PDF, SVG and PNG |
| `evifig.assets` | `IconLibrary` (licence-checked icons), `rasterize_svg` |
| `evifig.paper` | `run_paper_pipeline`, the Python form of `evifig paper` |

`IconLibrary` reads a manifest that lists each icon's file, licence, author and source. It refuses
anything other than CC0, MIT or public domain, and `used()` returns the icons a figure drew, for
its provenance record. No icons are bundled.

## Figure contracts

A contract is a YAML file that states the scientific claim before any plotting happens. The paper
pipeline writes one per figure; you can also write them by hand when you need exact control.
This is [`examples/demo/figure.yaml`](https://github.com/foreverrrree/evifig/blob/main/examples/demo/figure.yaml):

```yaml
figure_id: fig_demo
title: Example treatment effects
scientific_claim:
  primary:
    statement: Treatment was associated with a larger response estimate than control.
study_design:
  type: systematic_review
panels:
  a:
    role: primary_effect
    plot: forest
    source: results.csv
    columns:
      label: label
      estimate: estimate
      lower: lower
      upper: upper
    null: 1.0
    ratio: true
    xlabel: Risk ratio (95% CI)
    semantic_color: intervention
journal:
  target: nature
size:
  width: single
  height_mm: 65
reviewer_risks:
  - heterogeneity
  - subgroup overinterpretation
prohibited_encodings:
  - 3d
  - rainbow_colormap
  - red_green_only
output:
  stem: output/fig_demo
```

```bash
evifig plan  examples/demo/figure.yaml   # validate and print the contract
evifig qa    examples/demo/figure.yaml   # render and print the QA report
evifig build examples/demo/figure.yaml   # render, QA, and write provenance
```

`build` writes `fig_demo.pdf`, `.svg`, `.png`, `fig_demo_qa.json` and `fig_demo_provenance.json`
under `examples/demo/output/`. To start a new contract from a template:

```bash
evifig new fig2 --journal jama --type rct    # writes fig2.yaml
```

Validation fails when the claim statement, study type, journal target, or a panel's `role` or
`plot` is missing. `prohibited_encodings` accepts `truncated_y_axis`, `3d`, `rainbow_colormap`,
`barplot_for_continuous_raw_data` and `red_green_only`.

Besides `forest`, `distribution`, `longitudinal`, `roc` and `heatmap`, a panel's `plot` can be one
of the types below. `columns` maps each role to a column of the panel's `source` table; roles in
brackets are optional. `xlabel` and `ylabel` work on every panel.

| `plot` | `columns` | Other keys |
| --- | --- | --- |
| `survival` | time, event, [group] | `ci`, `censor_marks` |
| `cumulative_incidence` | time, event, [group] | `cause` |
| `mean_error` | group, value | `error` (`ci95`, `sd`, `sem`), `order` |
| `violin` | group, value | `order`, `show_points` |
| `paired` | before, after | `labels` |
| `histogram` | value, [group] | `bins`, `density` |
| `spaghetti` | subject, time, value, [group] | |
| `grouped_bar` | category, group, value, [lower, upper] | |
| `stacked_bar` | category, segment, value | `percent`, `segment_order` |
| `correlation` | x, y | `method` (`pearson`, `spearman`) |
| `bland_altman` | a, b | `percent` |
| `waterfall` | value, [category] | `order` |
| `volcano` | log2fc, p, [label] | `fc_threshold`, `p_threshold`, `label_top` |
| `manhattan` | chrom, pos, p | `threshold`, `suggestive` |
| `pr_curve` | truth, score | |
| `calibration` | truth, prob | `bins`, `strategy` |
| `decision_curve` | truth, prob | `label` |
| `funnel` | estimate, se | `ratio`, `pooled`, `contours` |
| `rob_summary` | judgements (a list of columns), [weight] | `tool`, `overall`, `domains` |
| `network` | a, b, [k] | `edge_labels` |

The traffic-light plot, the swimmer plot and the two flow diagrams take nested inputs, so they are
called from Python rather than from a contract.

## Journal profiles

| Profile | Single / double column (mm) | Max height (mm) | Text size | Source status |
| --- | --- | --- | --- | --- |
| `nature` | 89 / 183 | 170 | 5 to 7 pt | official pages, checked 2026-09-19 |
| `nature_medicine` | inherits `nature`, up to 6 display items | 170 | 5 to 7 pt | official pages, checked 2026-09-19 |
| `jama` | 88 / 178 | 180 | at least 7 pt | official page checked 2026-09-19; dimensions are internal defaults |
| `nejm` | 89 / 178 | 180 | at least 7 pt | partly official, checked 2026-09-19; dimensions are internal defaults |
| `generic_biomedical` | 90 / 180 | 180 | at least 5 pt | internal default |

Each YAML file in [`evifig/journal/`](https://github.com/foreverrrree/evifig/tree/main/evifig/journal) records the official URLs it was
built from and the date they were read. Where the official page gives no production dimensions,
the profile says so and the numbers are labelled as conservative defaults rather than journal
requirements. Check the journal's current instructions before final submission.

## Trust model

Every automatically planned figure is marked `review_required`.

EviFig does not invent missing data, recompute analyses without telling you, or assume that
every detectable result belongs in the main manuscript. An estimate is marked `MATCHED` only when
it and its reported limits match one unique structured source row within tolerance. Figures built
from manuscript text alone are labelled as review-only candidates.

The order of priorities, used for every design decision:

**truth > statistical correctness > reproducibility > interpretability > visual hierarchy > journal compliance > aesthetics**

## Using EviFig with a coding agent

The repository carries its own instructions for coding agents. [`AGENTS.md`](https://github.com/foreverrrree/evifig/blob/main/AGENTS.md) and
[`CLAUDE.md`](https://github.com/foreverrrree/evifig/blob/main/CLAUDE.md) hold ten rules (no plotting before a contract, no invented numbers, render
and run QA before calling a figure done), and [`skills/evifig/`](https://github.com/foreverrrree/evifig/tree/main/skills/evifig) is an agent
skill with four role prompts: figure architect, skeptical statistical reviewer, graphics editor
and reviser. Agents that read `AGENTS.md` pick the rules up when they work in this repository. For
Claude Code in other projects, copy the skill:

```bash
cp -r skills/evifig ~/.claude/skills/
```

Prompts that work well:

| Goal | Prompt |
| --- | --- |
| First pass on a paper | `Run evifig paper on manuscript.docx for Nature Medicine and explain every NOT_FOUND estimate in consistency_report.json. Do not change any number.` |
| Plan before plotting | `Using skills/evifig/prompts/architect.md, write a figure contract for Figure 2 (primary outcome forest plot and Kaplan–Meier curve). No plotting code yet.` |
| Statistical review | `Review output/paper-demo/fig_auto_01 as the skeptical statistical reviewer in skills/evifig/prompts/scientific-qa.md and list CRITICAL, MAJOR and MINOR findings.` |
| Grant template | `The grant template places figures at 157 mm. Run audit_final_size on fig1.py with placed_width_mm=157 and fix every FAIL without touching the data.` |
| CI gate | `Add a CI step that runs evifig paper with --strict so a mistyped estimate fails the build.` |

## Development

```bash
pytest -q                                  # unit tests plus every gallery script
python examples/gallery/make_images.py     # rebuild the images in docs/images
```

`tests/test_examples.py` runs each gallery script and the worked example, so the code in this
README is tested on every push.

## Citation

If EviFig helped you make figures for a paper or a grant, please cite it. GitHub's
"Cite this repository" button reads [`CITATION.cff`](https://github.com/foreverrrree/evifig/blob/main/CITATION.cff).

```bibtex
@software{kang_evifig,
  author  = {Kang, Sung-Woo},
  title   = {{EviFig: an agent-friendly compiler for publication-quality biomedical figures}},
  year    = {2026},
  version = {0.6.0},
  url     = {https://github.com/foreverrrree/evifig},
  license = {Apache-2.0}
}
```

## License

Apache License 2.0. See [`LICENSE`](https://github.com/foreverrrree/evifig/blob/main/LICENSE) and [`NOTICE`](https://github.com/foreverrrree/evifig/blob/main/NOTICE).

## Acknowledgements

The rule of writing a figure contract before plotting, and the habit of checking glyph size and
collisions at final print size, were shaped by
[nature-skills](https://github.com/Yuan1z0825/nature-skills) (Apache-2.0). EviFig contains no
code from that project.
