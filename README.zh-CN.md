<div align="center">

# EviFig

从生物医学论文稿件和结果文件生成投稿用图，
并把正文里的每个效应估计值逐条对到原始结果表的行。

[English](README.md) | [한국어](README.ko.md) | 简体中文 | [日本語](README.ja.md)

[![tests](https://github.com/foreverrrree/evifig/actions/workflows/tests.yml/badge.svg)](https://github.com/foreverrrree/evifig/actions/workflows/tests.yml)
[![PyPI](https://img.shields.io/pypi/v/evifig.svg)](https://pypi.org/project/evifig/)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](pyproject.toml)
[![Cite](https://img.shields.io/badge/cite-CITATION.cff-2ea44f.svg)](CITATION.cff)

</div>

> 本文是英文 [README](README.md) 的中文版。两者内容不一致时，以英文版为准。

<p align="center">
  <img src="docs/images/overview.png" width="100%" alt="EviFig 流程：读取稿件和结果文件，把正文估计值与原始行核对，写出图表契约，渲染为 PDF、SVG、PNG，运行 QA，最后交给人工审阅。">
</p>

EviFig 同时读取论文稿件（DOCX、PDF、TXT 或 Markdown）和放在它旁边的结果表，生成合作者和审稿人可以逐项核对的图：
文字可编辑的矢量 PDF 与 SVG；一份 YAML 契约，写明每个面板展示什么、数字来自哪个文件；一份 QA 报告；以及 Results
部分出现的全部效应估计值清单，每一条都标出它对上的原始行。

它面向临床研究和荟萃分析论文（RCT、队列研究、系统综述与荟萃分析、网状荟萃分析、诊断准确性研究），也能画基金申请书和研究方案里常用的研究设计示意图与进度表。

EviFig 不做统计分析。正文里的数字如果在结果文件中找不到，它会报告出来，不会去改数字。

同一个包里还有 32 个绘图函数，覆盖临床论文最常用的图：从带风险人数表的 Kaplan–Meier 曲线，到偏倚风险图、漏斗图、校准曲线和决策曲线、火山图，以及数字对不上就拒绝绘制的 PRISMA 和 CONSORT 流程图。

上面这张流程图本身也是用 EviFig 的示意图函数画的（[examples/gallery/overview.py](examples/gallery/overview.py)），并通过了终稿尺寸检查。

## 目录

- [安装](#安装)
- [快速开始：从稿件到图](#快速开始从稿件到图)
- [示例图库](#示例图库)
- [Python API 示例](#python-api-示例)
- [图表契约](#图表契约)
- [期刊配置](#期刊配置)
- [信任模型](#信任模型)
- [与编程 Agent 配合使用](#与编程-agent-配合使用)
- [开发](#开发)
- [引用](#引用)

## 安装

```bash
pip install evifig
evifig doctor
```

如果要修改 EviFig 本身，请从克隆的仓库安装：

```bash
git clone https://github.com/foreverrrree/evifig.git
cd evifig
pip install -e ".[dev]"
```

需要 Python 3.10 或更高版本。`evifig doctor` 会检查七个运行依赖（matplotlib、numpy、pandas、PyYAML、
python-docx、pypdf、openpyxl），全部可以导入时输出 `"overall": "PASS"`。

只有在示意图里使用图标时，才需要系统库 librsvg 和 cairo（Debian、Ubuntu 用 `apt install librsvg2-2`，macOS 用
`brew install librsvg`）。其余功能不依赖它们。

## 快速开始：从稿件到图

```bash
evifig paper /path/to/manuscript.docx --journal nature_medicine
```

默认用法就是这一行，不需要手写 YAML。EviFig 会依次：

1. 读取 DOCX、PDF、TXT 或 Markdown 稿件；
2. 判断研究类型（RCT、队列、系统综述或荟萃分析、NMA、诊断研究）；
3. 从 Results 部分提取 RR、OR、HR、MD、SMD、AUC 估计值及其 95% 置信区间；
4. 查找稿件旁边的 CSV、TSV、XLSX、JSON 结果文件，并取出 DOCX 中嵌入的表格；
5. 根据列名判断每张表适合哪种图（森林图、生存曲线、ROC、纵向变化、分布）；
6. 把稿件中的每个估计值与结果表的行逐条核对；
7. 为每张识别出的表写一份候选图表契约；
8. 渲染为 PDF、SVG 和 PNG；
9. 运行基于规则的 QA（字号、裁切、尺寸、SVG 文字是否可编辑、PDF 是否完好）；
10. 生成图注草稿、来源清单和审阅报告。

### 完整示例

[`examples/paper/`](examples/paper) 里有一份虚构的稿件和一张结果表。稿件报告了三个相对危险度（RR），其中一个置信区间上限故意写错：
正文写的是 2.64，表里是 2.46。

```text
examples/paper/
├── manuscript.md              Results：三个带 95% CI 的 RR，其中一个抄错
└── analysis/
    └── subgroup_effects.csv   subgroup, rr, lower, upper
```

```bash
evifig paper examples/paper/manuscript.md --journal nature --output output/paper-demo
```

运行后输出一份摘要（此处有删节）：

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

`consistency_report.json` 逐条列出正文中找到的估计值：

| 稿件中的估计值 | 状态 | 对上的原始行 |
| --- | --- | --- |
| RR 1.54, 95% CI 1.31–1.82 | `MATCHED` | `Overall`（第 0 行） |
| RR 1.46, 95% CI 1.22–1.75 | `MATCHED` | `Chemotherapy`（第 1 行） |
| RR 1.72, 95% CI 1.20–2.64 | `NOT_FOUND` | 无（表中为 1.20–2.46） |

<p align="center">
  <img src="docs/images/paper_fig_auto_01.png" width="380" alt="根据 subgroup_effects.csv 自动生成的森林图">
</p>

上图就是 `fig_auto_01.png`。它是从结果表画的，不是从正文画的，所以显示的是正确的 2.46。同时生成的还有图注草稿
（`figure_legend.md`）和 QA 报告（`qa.json`，各项均为 `PASS`），契约上标有 `review_required`。

在 GitHub Actions 等持续集成环境中加上 `--strict`。只要有图没通过 QA，或有估计值为 `NOT_FOUND`、`AMBIGUOUS`，
命令就以退出码 2 结束：

```bash
evifig paper examples/paper/manuscript.md --journal nature --output output/paper-demo --strict
echo $?    # 2
```

### 指定结果文件

```bash
evifig paper manuscript.docx \
  --results analysis/ tables/ supplementary_results.xlsx \
  --journal jama \
  --output evifig-paper
```

不给 `--results` 时，会查找稿件所在目录的文件，以及名为 `analysis`、`analyses`、`results`、`result`、`tables`、
`data`、`outputs`、`output` 的子目录。

### 如何识别结果表

列名不区分大小写，空格和连字符按下划线处理（`CI lower` 视为 `ci_lower`）。按下表从上到下检查，第一条符合的规则决定图的类型。

| 图 | 必需列 | 可选列 |
| --- | --- | --- |
| 森林图（Forest） | estimate, lower, upper | label, weight |
| 生存曲线（Survival） | time, event | group |
| ROC | truth, score | |
| 纵向变化（Longitudinal） | time, estimate | lower, upper |
| 分布（Distribution） | group, value | |

各角色可识别的列名：

| 角色 | 列名 |
| --- | --- |
| estimate | `estimate`, `effect`, `rr`, `or`, `hr`, `md`, `smd`, `beta`, `coef`, `coefficient` |
| lower | `lower`, `lcl`, `ci_low`, `ci_lower`, `lower_ci`, `lower95`, `ci_l` |
| upper | `upper`, `ucl`, `ci_high`, `ci_upper`, `upper_ci`, `upper95`, `ci_u` |
| label | `label`, `study`, `studies`, `subgroup`, `outcome`, `variable`, `term`, `comparison`（都没有时取第一列） |
| weight | `weight`, `weight_percent`, `weight_pct` |
| time | `time`, `visit`, `week`, `month`, `day`, `followup`, `follow_up` |
| event | `event`, `status`, `death`, `outcome_event` |
| group | `group`, `arm`, `treatment`, `intervention` |
| truth | `truth`, `y_true`, `actual`, `class`, `label_true` |
| score | `score`, `probability`, `risk`, `prediction`, `predicted` |
| value | `value`, `score`, `measurement`, `y` |

估计值列最好直接用指标命名。列名为 `rr`、`or`、`hr` 时使用对数坐标轴，无效线在 1；`md`、`smd` 时使用线性坐标轴，无效线在 0。
如果列名只是 `estimate`，会按比值处理，其中若有负的均值差，校验会失败。

### 从稿件中提取什么

EviFig 查找 `RR`、`OR`、`HR`、`MD`、`SMD`、`AUC` 后面的数字，以及紧随其后的 `95% CI a–b`（如果有）。两个界值之间可以是连字符、
en dash、em dash、`to` 或逗号。

只读取 Results 部分：从 `Results` 标题开始，到 `Discussion` 或 `Conclusion` 标题结束。只写着这个词的一行、`## Results` 这样的
Markdown 标题，以及像 [`examples/paper/manuscript.md`](examples/paper/manuscript.md) 那样下面加一行短横线的标题都能识别。
找不到这样的标题时会扫描全文。

估计值标为 `MATCHED` 的条件是：在同一指标的列中，恰好有一行的估计值和正文报告的置信区间界值都吻合，吻合标准为绝对误差 0.005 或相对误差
0.5% 以内。符合的行有两行以上时为 `AMBIGUOUS`，一行都没有时为 `NOT_FOUND`。

如果没有识别出任何结果表，EviFig 仍可以用稿件中写出的估计值拼出一张仅供审阅的森林图（`source_mode: manuscript_claims`）。
这类图不会被当作原始数据。

### 输出

```text
output/paper-demo/
├── REPORT.md                  找到、核对、渲染了什么
├── summary.json
├── source_manifest.json       稿件 SHA-256、输入文件、Python 与平台信息
├── manuscript_claims.json     每个估计值及其上下文
├── consistency_report.json    每个估计值的 MATCHED / AMBIGUOUS / NOT_FOUND
├── result_inventory.json      每张表判定的图类型和列映射
├── manuscript_text.txt
├── _embedded_tables/          从 DOCX 取出的表格（仅 DOCX 输入）
├── _derived/                  仅从稿件提取的估计值（仅回退模式）
└── fig_auto_01/
    ├── figure.yaml            图表契约，review_status: review_required
    ├── figure_legend.md
    ├── fig_auto_01.pdf
    ├── fig_auto_01.svg
    ├── fig_auto_01.png
    └── qa.json
```

## 示例图库

点击图片可打开生成它的脚本。脚本在仓库根目录运行，先通过终稿尺寸检查，再把 PDF、SVG、PNG 写到 `output/gallery/`。标注*模拟数据*的图使用固定种子的随机数据，标注*示例*的计数和判定是编造的，两者都只用来展示版式。

### 系统综述与荟萃分析

<table>
  <tr>
    <td align="center" width="33%"><a href="examples/gallery/forest_table.py"><img src="docs/images/forest_table.png" width="270" alt="带数值表的森林图"></a><br><sub>带数值表的森林图</sub></td>
    <td align="center" width="33%"><a href="examples/gallery/funnel.py"><img src="docs/images/funnel.png" width="270" alt="漏斗图"></a><br><sub>带显著性等高线的漏斗图（模拟数据）</sub></td>
    <td align="center" width="33%"><a href="examples/gallery/network.py"><img src="docs/images/network.png" width="270" alt="网络图"></a><br><sub>比较网络（示例）</sub></td>
  </tr>
  <tr>
    <td align="center" colspan="3"><a href="examples/gallery/rob_traffic_light.py"><img src="docs/images/rob_traffic_light.png" width="560" alt="偏倚风险交通灯图"></a><br><sub>RoB 2 偏倚风险交通灯图（示例）</sub></td>
  </tr>
  <tr>
    <td align="center" colspan="3"><a href="examples/gallery/rob_summary.py"><img src="docs/images/rob_summary.png" width="640" alt="偏倚风险汇总图"></a><br><sub>各领域的偏倚风险（示例）</sub></td>
  </tr>
  <tr>
    <td align="center" colspan="3"><a href="examples/gallery/prisma.py"><img src="docs/images/prisma.png" width="820" alt="PRISMA 2020 流程图"></a><br><sub>PRISMA 2020 流程图（示例计数）</sub></td>
  </tr>
</table>

### 临床试验与队列研究

<table>
  <tr>
    <td align="center" width="33%"><a href="examples/gallery/kaplan_meier.py"><img src="docs/images/kaplan_meier.png" width="270" alt="Kaplan–Meier 曲线"></a><br><sub>Kaplan–Meier 曲线（模拟数据）</sub></td>
    <td align="center" width="33%"><a href="examples/gallery/km_risk_table.py"><img src="docs/images/km_risk_table.png" width="270" alt="带风险人数的 Kaplan–Meier 曲线"></a><br><sub>95% 置信带、删失标记和风险人数（模拟数据）</sub></td>
    <td align="center" width="33%"><a href="examples/gallery/cumulative_incidence.py"><img src="docs/images/cumulative_incidence.png" width="270" alt="累积发生率"></a><br><sub>存在竞争事件时的累积发生率（模拟数据）</sub></td>
  </tr>
  <tr>
    <td align="center"><a href="examples/gallery/waterfall.py"><img src="docs/images/waterfall.png" width="270" alt="瀑布图"></a><br><sub>按 RECIST 疗效着色的瀑布图（模拟数据）</sub></td>
    <td align="center"><a href="examples/gallery/swimmer.py"><img src="docs/images/swimmer.png" width="270" alt="泳道图"></a><br><sub>泳道图（模拟数据）</sub></td>
    <td align="center"><a href="examples/gallery/longitudinal.py"><img src="docs/images/longitudinal.png" width="270" alt="随时间变化的估计值"></a><br><sub>各时间点均值与 95% CI（模拟数据）</sub></td>
  </tr>
  <tr>
    <td align="center" colspan="3"><a href="examples/gallery/consort.py"><img src="docs/images/consort.png" width="640" alt="CONSORT 2010 流程图"></a><br><sub>CONSORT 2010 流程图（示例计数）</sub></td>
  </tr>
</table>

### 连续型和分类结局

<table>
  <tr>
    <td align="center" width="33%"><a href="examples/gallery/mean_error.py"><img src="docs/images/mean_error.png" width="270" alt="带均值和置信区间的点图"></a><br><sub>全部观测值、均值和 95% CI（模拟数据）</sub></td>
    <td align="center" width="33%"><a href="examples/gallery/distribution.py"><img src="docs/images/distribution.png" width="270" alt="分布图"></a><br><sub>全部观测值加箱线图（模拟数据）</sub></td>
    <td align="center" width="33%"><a href="examples/gallery/violin.py"><img src="docs/images/violin.png" width="270" alt="小提琴图"></a><br><sub>标出中位数和四分位数的小提琴图（模拟数据）</sub></td>
  </tr>
  <tr>
    <td align="center"><a href="examples/gallery/paired.py"><img src="docs/images/paired.png" width="270" alt="配对图"></a><br><sub>配对测量（模拟数据）</sub></td>
    <td align="center"><a href="examples/gallery/spaghetti.py"><img src="docs/images/spaghetti.png" width="270" alt="意大利面图"></a><br><sub>个体轨迹与组均值（模拟数据）</sub></td>
    <td align="center"><a href="examples/gallery/histogram.py"><img src="docs/images/histogram.png" width="270" alt="直方图"></a><br><sub>叠加的直方图（模拟数据）</sub></td>
  </tr>
  <tr>
    <td align="center"><a href="examples/gallery/grouped_bar.py"><img src="docs/images/grouped_bar.png" width="270" alt="分组柱状图"></a><br><sub>百分比及 Wilson 95% CI（模拟数据）</sub></td>
    <td align="center" colspan="2"><a href="examples/gallery/stacked_bar.py"><img src="docs/images/stacked_bar.png" width="560" alt="堆积柱状图"></a><br><sub>Likert 量表回答，100% 堆积（模拟数据）</sub></td>
  </tr>
</table>

### 一致性、预测模型与组学

<table>
  <tr>
    <td align="center" width="33%"><a href="examples/gallery/correlation.py"><img src="docs/images/correlation.png" width="270" alt="相关散点图"></a><br><sub>带最小二乘拟合线的相关散点图（模拟数据）</sub></td>
    <td align="center" width="33%"><a href="examples/gallery/bland_altman.py"><img src="docs/images/bland_altman.png" width="270" alt="Bland–Altman 图"></a><br><sub>Bland–Altman 一致性（模拟数据）</sub></td>
    <td align="center" width="33%"><a href="examples/gallery/heatmap.py"><img src="docs/images/heatmap.png" width="270" alt="相关热图"></a><br><sub>标注数值的相关热图（模拟数据）</sub></td>
  </tr>
  <tr>
    <td align="center"><a href="examples/gallery/roc.py"><img src="docs/images/roc.png" width="270" alt="ROC 曲线"></a><br><sub>ROC 曲线（模拟数据）</sub></td>
    <td align="center"><a href="examples/gallery/pr_curve.py"><img src="docs/images/pr_curve.png" width="270" alt="精确率–召回率曲线"></a><br><sub>精确率–召回率曲线（模拟数据）</sub></td>
    <td align="center"><a href="examples/gallery/calibration.py"><img src="docs/images/calibration.png" width="270" alt="校准图"></a><br><sub>按风险十分位的校准图（模拟数据）</sub></td>
  </tr>
  <tr>
    <td align="center"><a href="examples/gallery/decision_curve.py"><img src="docs/images/decision_curve.png" width="270" alt="决策曲线"></a><br><sub>决策曲线分析（模拟数据）</sub></td>
    <td align="center"><a href="examples/gallery/volcano.py"><img src="docs/images/volcano.png" width="270" alt="火山图"></a><br><sub>标出显著基因名的火山图（模拟数据）</sub></td>
    <td></td>
  </tr>
  <tr>
    <td align="center" colspan="3"><a href="examples/gallery/manhattan.py"><img src="docs/images/manhattan.png" width="820" alt="曼哈顿图"></a><br><sub>曼哈顿图（模拟数据）</sub></td>
  </tr>
</table>

### 多面板图与示意图

<table>
  <tr>
    <td align="center" colspan="3"><a href="examples/gallery/multipanel.py"><img src="docs/images/multipanel.png" width="820" alt="三面板图"></a><br><sub>双栏宽的 a 到 c 三面板图（b、c 为模拟数据）</sub></td>
  </tr>
  <tr>
    <td align="center" colspan="3"><a href="examples/gallery/schematic.py"><img src="docs/images/schematic.png" width="820" alt="研究设计示意图"></a><br><sub>以毫米为单位绘制的研究设计示意图</sub></td>
  </tr>
  <tr>
    <td align="center" colspan="3"><a href="examples/gallery/gantt.py"><img src="docs/images/gantt.png" width="640" alt="项目进度表"></a><br><sub>项目进度表</sub></td>
  </tr>
</table>

## Python API 示例

所有示例都以同样两行开头。加载并应用期刊配置后，字号、线宽和配色随之确定，PDF 和 SVG 中的文字保持为文字，不会转成轮廓。

```python
from evifig.journal import load_profile
from evifig.styles import apply_style, mm_to_inch

colors = apply_style(load_profile("nature"))   # returns the semantic palette
```

### 带数值表的森林图

数据是 [`examples/demo/results.csv`](examples/demo/results.csv)，共四列：`label`、`estimate`、`lower`、`upper`。下面是完整脚本。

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

<img src="docs/images/forest_table.png" width="560" alt="带数值表的森林图">

`forest_table_plot` 在绘图前先检查输入：每一行都要满足 lower ≤ estimate ≤ upper，数值必须有限，比值类指标必须为正。
需要权重列时传入 `weights=`，均值差则传入 `ratio=False, null=0`。

### 带风险人数表的 Kaplan–Meier 曲线

`time`、`event`（发生事件为 1，删失为 0）和 `arm` 是等长数组。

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

<img src="docs/images/km_risk_table.png" width="420" alt="带风险人数的 Kaplan–Meier 曲线">

`ci=True` 会画出逐点 95% 置信带（在 log(−log) 尺度上使用 Greenwood 方差，所以不会超出 0 到 1），`censor_marks=True` 在每个删失时间画一个刻度，`number_at_risk_table` 统计上方曲线每个 x 刻度处仍处于风险中的人数。如果另一种事件（常见的是死亡）先发生，使所研究的事件不可能再发生，1 − KM 会高估发生率。这时请用 `cumulative_incidence_plot`：它接受事件编码 0（删失）、1、2，画出 Aalen–Johansen 估计。完整脚本：[`kaplan_meier.py`](examples/gallery/kaplan_meier.py)、[`km_risk_table.py`](examples/gallery/km_risk_table.py)、[`cumulative_incidence.py`](examples/gallery/cumulative_incidence.py)。

### ROC 曲线

```python
ax, auc = roc_plot(ax, truth, score, color=colors["intervention"])   # truth is 0 or 1
```

<img src="docs/images/roc.png" width="280" alt="ROC 曲线">

`roc_plot` 返回坐标轴和用梯形法计算的 AUC，并把 AUC 写进图例。
完整脚本：[`examples/gallery/roc.py`](examples/gallery/roc.py)。

### 随时间变化的估计值

```python
weeks = np.array([0, 2, 4, 8, 12])
for name, slope, color in [("Control", -0.15, colors["control"]),
                           ("Treatment", -0.45, colors["intervention"])]:
    ...  # simulate 60 participants, then the mean and 95% CI half-width at each visit
    longitudinal_plot(ax, weeks, mean, mean - half, mean + half, label=name, color=color)

ax.set(xlabel="Week", ylabel="Symptom score, mean (95% CI)", xticks=weeks)
ax.legend(frameon=False)
```

<img src="docs/images/longitudinal.png" width="420" alt="随时间变化的估计值">

完整脚本：[`examples/gallery/longitudinal.py`](examples/gallery/longitudinal.py)。

### 分布

箱线图上叠加每一个观测值。读者能直接看到样本量和数据的离散程度，而不是只有一根柱子和一条误差线。

```python
distribution_plot(ax, groups, values,
                  colors=[colors["control"], colors["intervention_secondary"], colors["intervention"]])
ax.set_ylabel("Biomarker level (arbitrary units)")
```

<img src="docs/images/distribution.png" width="340" alt="分布图">

完整脚本：[`examples/gallery/distribution.py`](examples/gallery/distribution.py)。

### 热图

画相关系数时把 `vmin` 和 `vmax` 固定为 -1 和 1，白色才代表 0。`annotate=True` 会在每个格子里写出数值，并按格子颜色选用黑字或白字；`mask` 用来隐藏重复的那一半三角。

```python
upper = np.triu(np.ones_like(corr, dtype=bool), k=1)
heatmap_plot(ax, corr, row_labels=names, col_labels=names, cmap="RdBu_r", vmin=-1, vmax=1,
             annotate=True, mask=upper, colorbar_label="Pearson r")
```

<img src="docs/images/heatmap.png" width="380" alt="相关热图">

完整脚本：[`examples/gallery/heatmap.py`](examples/gallery/heatmap.py)。

### 偏倚风险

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

<img src="docs/images/rob_traffic_light.png" width="560" alt="偏倚风险交通灯图">

`tool` 可以是 `"rob2"`、`"robins-i"`、`"rob1"`（最初的 Cochrane 工具）或 `"quadas2"`。它决定领域名称和允许的判定，所以 RoB 2 表里出现 "Serious" 这类 ROBINS-I 用语时会直接报错，而不是照样画出来。大小写不影响。每个圆圈除了颜色还带一个符号（+、−、×、!、?），黑白打印也能看懂。交通灯图按毫米排版，尺寸随研究名称的长短而定；图库里的八项试验连同右侧的领域说明宽 119 mm。`rob_summary_plot` 接受同一张表，`weights=` 可以给每项研究加权，例如用它在荟萃分析中的权重。

### 会核对数字的 PRISMA 和 CONSORT 流程图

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

<img src="docs/images/prisma.png" width="100%" alt="PRISMA 2020 流程图">

绘图之前，`prisma_flow` 会检查检索到的记录数减去移除的记录数是否等于筛选的记录数，并依次核对到纳入研究的报告。把筛选的记录数写成 1,441，下一个框也会对不上，于是得到的不是图，而是：

```text
ValueError: flow diagram counts do not add up:
  records screened: 1,441 but 1,440 expected
  reports sought for retrieval: 138 but 139 expected
```

`strict=False` 时照样画图，并返回问题清单。框的大小取决于其中的文字，长行会自动换行，直到整张图不超过 `max_width_mm`（默认 183 mm）。`consort_flow` 对随机试验做同样的检查：评估人数减去排除人数必须等于随机人数，各组人数相加必须等于随机人数，每组的分析人数加上排除于分析之外的人数必须等于分配人数。完整脚本：[`prisma.py`](examples/gallery/prisma.py)、[`consort.py`](examples/gallery/consort.py)。

### 漏斗图

```python
funnel_plot(ax, rr, se, ratio=True, contours=True, xlabel="Risk ratio")
```

<img src="docs/images/funnel.png" width="400" alt="漏斗图">

比值类指标的估计值按原始尺度给出，标准误则给对数比值的标准误，与荟萃分析软件的输出一致。`pooled=` 传入你的荟萃分析得到的合并估计。不传时使用逆方差固定效应估计，并通过 `pooled_source` 一并返回，这样图例可以说明三角形以什么为中心。`contours=True` 会给单项研究达到 P < 0.10、0.05、0.01 的区域上色。

### 预测模型

```python
calibration_plot(ax1, outcome, predicted, bins=10)
decision_curve_plot(ax2, outcome, {"Full model": predicted, "Simple score": weaker})
pr_curve_plot(ax3, truth, {"Model A": score_a, "Model B": score_b})
```

<img src="docs/images/calibration.png" width="300" alt="校准图"> <img src="docs/images/decision_curve.png" width="420" alt="决策曲线">

校准图按预测风险的十分位分组，显示观察到的比例及其 Wilson 95% 区间；灰色条带是预测风险的分布，Brier 分数写在图上。决策曲线显示净获益 TP/n − FP/n × pt/(1 − pt)，并与全部治疗、全不治疗两种策略比较。平均精确率（average precision）采用 scikit-learn 的定义，有测试检查得分并列时两者结果一致。

### 标签互不重叠的火山图

```python
fig = plt.figure(figsize=(mm_to_inch(89), mm_to_inch(75)))
ax = fig.add_axes([0.14, 0.13, 0.82, 0.74])       # lay out first, then label
out = volcano_plot(ax, log2fc, p, labels=names, fc_threshold=1.0, p_threshold=1e-4,
                   label_top=10)
print(out["up"], out["down"], out["skipped"])     # skipped: labels with no free spot
```

<img src="docs/images/volcano.png" width="400" alt="火山图">

每个标签放在它的点周围第一个空位上。找不到位置的标签不会压在别的标签上，而是被省略并列入 `skipped`。之后再移动坐标轴会改变间距，所以请先定好版式再调用。`manhattan_plot` 不管染色体写成 `chr10` 还是 `10`，都按 1 到 22、X、Y、MT 排序，并隐藏会重叠的染色体名。

图库里的其他图（均值点图、配对连线图、小提琴图、直方图、意大利面图、分组和堆积柱状图、相关散点图、Bland–Altman 图、瀑布图、泳道图、网络图）和上面的函数一样，先接受 `ax`，再接受数据数组。每个图库脚本都是可以直接运行的完整程序。

### 多面板图

面板就是普通的 matplotlib 坐标轴。`label_panels` 按配置规定的字号加上粗体 a、b、c，`run_qa` 按期刊配置检查导出的文件。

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

<img src="docs/images/multipanel.png" width="100%" alt="三面板图">

完整脚本：[`examples/gallery/multipanel.py`](examples/gallery/multipanel.py)。

### 研究设计示意图：按实际排版宽度检查

基金申请书模板经常把 180 mm 宽的图缩到 157 mm 的版心宽度，字号也跟着变小。`mm_canvas` 创建一个以终稿毫米为单位的坐标轴，
`require_final_size(fig, placed_width_mm=157)` 检查缩放之后的字号。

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

<img src="docs/images/schematic.png" width="100%" alt="研究设计示意图">

`box` 会记住框内的文字，文字溢出框外时检查不通过。`mini_trend` 画的是没有 y 轴刻度的假设草图，不暗示任何具体数值。
完整脚本：[`examples/gallery/schematic.py`](examples/gallery/schematic.py)。

### 项目进度表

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

<img src="docs/images/gantt.png" width="100%" alt="项目进度表">

这里每一格是半年。网格线只画在表头，不会穿过条形上的文字。条形上的文字只有在白色与条形颜色的对比度达到 4.5:1 时才用白色，否则用深色。
完整脚本：[`examples/gallery/gantt.py`](examples/gallery/gantt.py)。

### 终稿尺寸检查会报告什么

[`examples/gallery/final_size_qa.py`](examples/gallery/final_size_qa.py) 故意做了一张有两个问题的图：一处 5.5 pt 的文字将以 157 mm 宽度印刷，
另一处文字比框还长。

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

溢出框外的文字在任何宽度下都不通过。5.5 pt 的文字在 180 mm 时通过，到 157 mm 时实际只有 4.8 pt，于是不通过。此外还会检查图边缘被裁掉的文字、
互相重叠的文字、碰到文字的图标；色相超过六种时给出警告。

### 函数一览

| 模块 | 函数 |
| --- | --- |
| `evifig.plots`（效应与综述） | `forest_plot`, `forest_table_plot`, `funnel_plot`, `network_plot`, `rob_traffic_light_plot`, `rob_summary_plot`, `prisma_flow`, `consort_flow` |
| `evifig.plots`（生存分析） | `kaplan_meier_plot`, `number_at_risk_table`, `cumulative_incidence_plot`, `km_table`, `cumulative_incidence` |
| `evifig.plots`（组间比较） | `mean_error_plot`, `distribution_plot`, `violin_plot`, `paired_plot`, `histogram_plot`, `longitudinal_plot`, `spaghetti_plot`, `grouped_bar_plot`, `stacked_bar_plot` |
| `evifig.plots`（关联） | `correlation_plot`, `bland_altman_plot`, `heatmap_plot` |
| `evifig.plots`（诊断与预测） | `roc_plot`, `pr_curve_plot`, `calibration_plot`, `decision_curve_plot`, `pr_curve`, `calibration_table`, `net_benefit` |
| `evifig.plots`（肿瘤学与组学） | `waterfall_plot`, `swimmer_plot`, `volcano_plot`, `manhattan_plot` |
| `evifig.plots`（排版） | `label_panels`, `place_labels`, `gantt_plot`, `mean_interval`, `wilson_interval` |
| `evifig.plots`（示意图） | `mm_canvas`, `box`, `arrow`, `panel_label`, `icon`, `image_panel`, `inset_mm`, `mini_trend` |
| `evifig.qa` | `run_qa`（最小字号、裁切、高度、SVG 文字可编辑、PDF），`audit_final_size`，`require_final_size` |
| `evifig.journal` | `load_profile("nature" \| "nature_medicine" \| "jama" \| "nejm" \| "generic_biomedical")` |
| `evifig.styles` | `apply_style`, `mm_to_inch`, `SEMANTIC_COLORS` |
| `evifig.export` | `export_figure(fig, stem)`：保存 PDF、SVG、PNG |
| `evifig.assets` | `IconLibrary`（检查许可证的图标库），`rasterize_svg` |
| `evifig.paper` | `run_paper_pipeline`：`evifig paper` 的 Python 接口 |

`IconLibrary` 读取一份清单（manifest），其中记录每个图标的文件、许可证、作者和来源。CC0、MIT、公有领域以外的许可证一律拒绝；
`used()` 返回一张图实际用到的图标，可以写进来源记录。仓库本身不附带图标文件。

## 图表契约

图表契约（figure contract）是一个 YAML 文件，在动手画图之前写明这张图要支持的科学结论。paper 流程会为每张图写一份；需要精细控制时也可以手写。
下面是 [`examples/demo/figure.yaml`](examples/demo/figure.yaml)：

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
evifig plan  examples/demo/figure.yaml   # 校验并打印契约
evifig qa    examples/demo/figure.yaml   # 渲染并打印 QA 报告
evifig build examples/demo/figure.yaml   # 渲染、QA，并写出来源记录
```

`build` 会在 `examples/demo/output/` 下写出 `fig_demo.pdf`、`.svg`、`.png`、`fig_demo_qa.json` 和
`fig_demo_provenance.json`。新的契约可以从模板开始：

```bash
evifig new fig2 --journal jama --type rct    # 生成 fig2.yaml
```

缺少结论陈述、研究类型、目标期刊，或者某个面板缺少 `role`、`plot` 时，校验失败。`prohibited_encodings` 可用的值有
`truncated_y_axis`、`3d`、`rainbow_colormap`、`barplot_for_continuous_raw_data`、`red_green_only`。

除了 `forest`、`distribution`、`longitudinal`、`roc`、`heatmap`，面板的 `plot` 还可以是下表中的类型。`columns` 把每个角色对应到面板 `source` 表中的一列，方括号里的角色可以省略。`xlabel` 和 `ylabel` 对所有面板都有效。

| `plot` | `columns` | 其他键 |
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
| `rob_summary` | judgements（列名列表）, [weight] | `tool`, `overall`, `domains` |
| `network` | a, b, [k] | `edge_labels` |

交通灯图、泳道图和两种流程图需要嵌套的输入，所以要从 Python 调用，不能写进契约。

## 期刊配置

| 配置 | 单栏 / 双栏宽度 (mm) | 最大高度 (mm) | 字号 | 来源状态 |
| --- | --- | --- | --- | --- |
| `nature` | 89 / 183 | 170 | 5 到 7 pt | 官方页面，2026-09-19 核对 |
| `nature_medicine` | 继承 `nature`，图表最多 6 个 | 170 | 5 到 7 pt | 官方页面，2026-09-19 核对 |
| `jama` | 88 / 178 | 180 | 不小于 7 pt | 官方页面 2026-09-19 核对，尺寸为内部默认值 |
| `nejm` | 89 / 178 | 180 | 不小于 7 pt | 部分经官方核对（2026-09-19），尺寸为内部默认值 |
| `generic_biomedical` | 90 / 180 | 180 | 不小于 5 pt | 内部默认值 |

[`evifig/journal/`](evifig/journal) 下的每个 YAML 文件都记录了依据的官方网址和核对日期。官方页面没有给出制作尺寸时，配置里会注明，
相应数字标为保守的默认值，而不是期刊要求。正式投稿前请再核对期刊当前的作者须知。

## 信任模型

所有自动规划的图都标为 `review_required`。

EviFig 不会编造缺失的数据，不会在不告知的情况下重新计算分析结果，也不会假定检测到的每个结果都该放进正文。只有当一个估计值及其报告的界值
在容差范围内与唯一一行原始数据吻合时，才标为 `MATCHED`。仅凭稿件正文生成的图标记为仅供审阅的候选图。

每一项设计决定都按下面的优先顺序取舍：

**truth > statistical correctness > reproducibility > interpretability > visual hierarchy > journal compliance > aesthetics**

（真实，统计正确，可重复，可解释，视觉层次，符合期刊要求，美观。）

## 与编程 Agent 配合使用

仓库自带给编程 Agent 的说明。[`AGENTS.md`](AGENTS.md) 和 [`CLAUDE.md`](CLAUDE.md) 里有十条规则（没有契约不画图，不编造数字，
完成渲染和 QA 之前不算完成等）；[`skills/evifig/`](skills/evifig) 是一个 Agent 技能，包含四个角色提示词：图表设计者、
挑剔的统计审稿人、图形编辑和修订者。会读取 `AGENTS.md` 的 Agent 在本仓库中工作时会自动遵守这些规则。要在其他项目里配合
Claude Code 使用，复制这个技能即可：

```bash
cp -r skills/evifig ~/.claude/skills/
```

可以直接复制的提示词：

| 目的 | 提示词 |
| --- | --- |
| 论文初查 | `按 Nature Medicine 标准对 manuscript.docx 运行 evifig paper，逐条解释 consistency_report.json 中 NOT_FOUND 的估计值。不要改任何数字。` |
| 先设计再画图 | `按照 skills/evifig/prompts/architect.md，为 Figure 2（主要结局森林图和 Kaplan–Meier 曲线）写图表契约。先不要写绘图代码。` |
| 统计审查 | `以 skills/evifig/prompts/scientific-qa.md 中统计审稿人的身份审查 output/paper-demo/fig_auto_01，按 CRITICAL、MAJOR、MINOR 分级列出问题。` |
| 基金申请书模板 | `申请书模板会把图缩到 157 mm 宽。对 fig1.py 用 placed_width_mm=157 运行 audit_final_size，在不改动数据的前提下修好所有 FAIL。` |
| 持续集成把关 | `加一个用 --strict 运行 evifig paper 的 CI 步骤，让抄错的估计值直接导致构建失败。` |

## 开发

```bash
pytest -q                                  # 单元测试和全部示例脚本
python examples/gallery/make_images.py     # 重新生成 docs/images 中的图片
```

`tests/test_examples.py` 会运行全部示例脚本和上面的完整示例，所以本文中的代码在每次 push 时都会被测试。

## 引用

如果 EviFig 帮你做了论文或基金申请书里的图，请引用它。GitHub 的 "Cite this repository" 按钮读取的是
[`CITATION.cff`](CITATION.cff)。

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

## 许可证

Apache License 2.0，见 [`LICENSE`](LICENSE) 和 [`NOTICE`](NOTICE)。

## 致谢

画图前先写图表契约的规则，以及在终稿印刷尺寸下检查字号和文字碰撞的习惯，受到了
[nature-skills](https://github.com/Yuan1z0825/nature-skills)（Apache-2.0）的影响。EviFig 不包含该项目的任何代码。
