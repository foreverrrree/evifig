<div align="center">

# PubFigure

生物医学論文の原稿と結果ファイルから投稿用の図を作り、
本文に書かれた推定値を元の結果表の行と一つずつ照合します。

[English](README.md) | [한국어](README.ko.md) | [简体中文](README.zh-CN.md) | 日本語

[![tests](https://github.com/foreverrrree/pubfigure/actions/workflows/tests.yml/badge.svg)](https://github.com/foreverrrree/pubfigure/actions/workflows/tests.yml)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](pyproject.toml)
[![Cite](https://img.shields.io/badge/cite-CITATION.cff-2ea44f.svg)](CITATION.cff)

</div>

> この文書は英語版 [README](README.md) の日本語版です。内容が食い違う場合は英語版に従ってください。

<p align="center">
  <img src="docs/images/overview.png" width="100%" alt="PubFigure の処理の流れ：原稿と結果ファイルを読み、本文の推定値を元の行と照合し、図の契約書を書き、PDF、SVG、PNG に描画して QA を行い、人のレビューに回します。">
</p>

PubFigure は論文原稿（DOCX、PDF、TXT、Markdown）と、その横に置かれた結果表を一緒に読み込み、共著者や査読者が
自分で確かめられる図を作ります。出力は、文字を編集できるベクター形式の PDF と SVG、各パネルが何を示し数値をどの
ファイルから取ったかを書いた YAML の契約書、QA レポート、そして Results の節に出てくる効果推定値の一覧です。
一覧の推定値には、それぞれ一致した元の行が書き添えられます。

想定しているのは臨床研究とメタアナリシスの論文（RCT、コホート研究、システマティックレビューとメタアナリシス、
ネットワークメタアナリシス、診断精度研究）です。研究計画書や科研費などの申請書に載せる研究デザイン図とスケジュール表も描けます。

統計解析は行いません。本文の数値が結果ファイルに見つからなければ、そのことを報告するだけで、数値には手を加えません。

上の流れ図も PubFigure の schematic 関数で描いたもので（[examples/gallery/overview.py](examples/gallery/overview.py)）、
最終サイズ検査を通っています。

## 目次

- [インストール](#インストール)
- [クイックスタート：原稿から図まで](#クイックスタート原稿から図まで)
- [ギャラリー](#ギャラリー)
- [Python API の例](#python-api-の例)
- [図の契約書](#図の契約書)
- [ジャーナルプロファイル](#ジャーナルプロファイル)
- [信頼モデル](#信頼モデル)
- [コーディングエージェントと使う](#コーディングエージェントと使う)
- [開発](#開発)
- [引用](#引用)

## インストール

```bash
git clone https://github.com/foreverrrree/pubfigure.git
cd pubfigure
pip install -e ".[dev]"

pubfigure doctor
```

Python 3.10 以上が必要です。`pubfigure doctor` は実行に必要な七つのパッケージ（matplotlib、numpy、pandas、PyYAML、
python-docx、pypdf、openpyxl）を確認し、すべて読み込めれば `"overall": "PASS"` を出力します。

schematic にアイコンを入れる場合に限り、システムライブラリの librsvg と cairo が必要です（Debian と Ubuntu は
`apt install librsvg2-2`、macOS は `brew install librsvg`）。それ以外の機能はこれらがなくても動きます。

## クイックスタート：原稿から図まで

```bash
pubfigure paper /path/to/manuscript.docx --journal nature_medicine
```

基本の使い方はこの一行で、YAML を書く必要はありません。PubFigure は次の順に処理します。

1. DOCX、PDF、TXT、Markdown の原稿を読む。
2. 研究の種類を判定する（RCT、コホート、システマティックレビューまたはメタアナリシス、NMA、診断研究）。
3. Results の節から RR、OR、HR、MD、SMD、AUC の推定値と 95% 信頼区間を取り出す。
4. 原稿の横にある CSV、TSV、XLSX、JSON の結果ファイルを探し、DOCX に埋め込まれた表も取り出す。
5. 列名から、表ごとに図の種類を決める（フォレストプロット、生存曲線、ROC、経時変化、分布）。
6. 原稿の推定値を結果表の行と一つずつ照合する。
7. 認識した表ごとに図の契約書の候補を書く。
8. PDF、SVG、PNG に描画する。
9. ルールに基づく QA を行う（文字サイズ、はみ出し、寸法、SVG の文字が編集可能か、PDF が壊れていないか）。
10. 図の説明文（legend）の下書き、出典の記録、レビュー用レポートを書く。

### 実際に動かしてみる

[`examples/paper/`](examples/paper) には架空の原稿が一つと結果表が一つ入っています。原稿にはリスク比（RR）が三つ出てきますが、
そのうち一つの信頼区間の上限をわざと書き間違えてあります。本文は 2.64、表は 2.46 です。

```text
examples/paper/
├── manuscript.md              Results：95% CI 付きの RR が三つ、うち一つは誤記
└── analysis/
    └── subgroup_effects.csv   subgroup, rr, lower, upper
```

```bash
pubfigure paper examples/paper/manuscript.md --journal nature --output output/paper-demo
```

実行すると次のような要約が出ます（一部省略）。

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

`consistency_report.json` には本文で見つかった推定値が一つずつ並びます。

| 原稿の推定値 | 状態 | 一致した元の行 |
| --- | --- | --- |
| RR 1.54, 95% CI 1.31–1.82 | `MATCHED` | `Overall`（0 行目） |
| RR 1.46, 95% CI 1.22–1.75 | `MATCHED` | `Chemotherapy`（1 行目） |
| RR 1.72, 95% CI 1.20–2.64 | `NOT_FOUND` | なし（表は 1.20–2.46） |

<p align="center">
  <img src="docs/images/paper_fig_auto_01.png" width="380" alt="subgroup_effects.csv から自動で作ったフォレストプロット">
</p>

上の図が `fig_auto_01.png` です。本文ではなく表から描いているので、正しい値 2.46 が入っています。図の説明文の下書き
（`figure_legend.md`）と QA レポート（`qa.json`、全項目 `PASS`）も一緒に出力され、契約書には `review_required` が付きます。

GitHub Actions などの継続的インテグレーションでは `--strict` を付けてください。QA を通らない図が一つでもあるか、
`NOT_FOUND` や `AMBIGUOUS` の推定値が一つでもあれば、終了コード 2 で終わります。

```bash
pubfigure paper examples/paper/manuscript.md --journal nature --output output/paper-demo --strict
echo $?    # 2
```

### 結果ファイルの場所を指定する

```bash
pubfigure paper manuscript.docx \
  --results analysis/ tables/ supplementary_results.xlsx \
  --journal jama \
  --output pubfigure-paper
```

`--results` を指定しないと、原稿と同じフォルダのファイルと、`analysis`、`analyses`、`results`、`result`、`tables`、
`data`、`outputs`、`output` という名前のサブフォルダを探します。

### 表の見分け方

列名は大文字と小文字を区別せず、空白とハイフンはアンダースコアとして読みます（`CI lower` は `ci_lower` になります）。
下の表の上から順に規則を当てはめ、最初に合った規則が図の種類を決めます。

| 図 | 必要な列 | あれば使う列 |
| --- | --- | --- |
| フォレストプロット（Forest） | estimate, lower, upper | label, weight |
| 生存曲線（Survival） | time, event | group |
| ROC | truth, score | |
| 経時変化（Longitudinal） | time, estimate | lower, upper |
| 分布（Distribution） | group, value | |

それぞれの役割として認識する列名は次のとおりです。

| 役割 | 列名 |
| --- | --- |
| estimate | `estimate`, `effect`, `rr`, `or`, `hr`, `md`, `smd`, `beta`, `coef`, `coefficient` |
| lower | `lower`, `lcl`, `ci_low`, `ci_lower`, `lower_ci`, `lower95`, `ci_l` |
| upper | `upper`, `ucl`, `ci_high`, `ci_upper`, `upper_ci`, `upper95`, `ci_u` |
| label | `label`, `study`, `studies`, `subgroup`, `outcome`, `variable`, `term`, `comparison`（なければ最初の列） |
| weight | `weight`, `weight_percent`, `weight_pct` |
| time | `time`, `visit`, `week`, `month`, `day`, `followup`, `follow_up` |
| event | `event`, `status`, `death`, `outcome_event` |
| group | `group`, `arm`, `treatment`, `intervention` |
| truth | `truth`, `y_true`, `actual`, `class`, `label_true` |
| score | `score`, `probability`, `risk`, `prediction`, `predicted` |
| value | `value`, `score`, `measurement`, `y` |

推定値の列は、なるべく指標の名前にしてください。`rr`、`or`、`hr` なら対数軸で基準線は 1、`md`、`smd` なら線形軸で基準線は 0 になります。
列名がただの `estimate` だと比として扱うため、負の平均差が入っていると検証で止まります。

### 原稿から読み取るもの

`RR`、`OR`、`HR`、`MD`、`SMD`、`AUC` の後に続く数値と、あればその後の `95% CI a–b` を探します。二つの限界値の間は
ハイフン、en dash、em dash、`to`、カンマのどれでもかまいません。

読むのは Results の節だけです。`Results` の見出しから始まり、`Discussion` か `Conclusion` の見出しで止まります。
見出しは、その語だけを書いた行、`## Results` のような Markdown の見出し、
[`examples/paper/manuscript.md`](examples/paper/manuscript.md) のように下にダッシュの行を引いた行のどれでも認識します。
そうした見出しがなければ原稿全体を読みます。

推定値が `MATCHED` になるのは、同じ指標の列の中で、推定値と本文に書かれた信頼区間の限界値がすべて一致する行がちょうど
一つあるときです。一致の基準は絶対誤差 0.005 または相対誤差 0.5% 以内です。そのような行が二つ以上なら `AMBIGUOUS`、
一つもなければ `NOT_FOUND` です。

結果表を一つも認識できなかった場合でも、原稿に書かれた推定値だけでレビュー用のフォレストプロットを作れます
（`source_mode: manuscript_claims`）。この図は元データとしては扱いません。

### 出力

```text
output/paper-demo/
├── REPORT.md                  何を見つけ、照合し、描いたか
├── summary.json
├── source_manifest.json       原稿の SHA-256、入力ファイル、Python とプラットフォーム
├── manuscript_claims.json     推定値とその前後の文
├── consistency_report.json    推定値ごとの MATCHED / AMBIGUOUS / NOT_FOUND
├── result_inventory.json      表ごとに判定した図の種類と列の対応
├── manuscript_text.txt
├── _embedded_tables/          DOCX から取り出した表（DOCX 入力のときのみ）
├── _derived/                  原稿だけから取り出した推定値（代替モードのときのみ）
└── fig_auto_01/
    ├── figure.yaml            契約書、review_status: review_required
    ├── figure_legend.md
    ├── fig_auto_01.pdf
    ├── fig_auto_01.svg
    ├── fig_auto_01.png
    └── qa.json
```

## ギャラリー

画像をクリックすると、その図を描いたスクリプトが開きます。スクリプトはリポジトリの最上位フォルダで実行し、
`output/gallery/` に PDF、SVG、PNG を書き出します。*シミュレーション* と書いた図はシードを固定した乱数データで、
レイアウトを見せるためのものです。

<table>
  <tr>
    <td align="center" width="33%"><a href="examples/gallery/forest_table.py"><img src="docs/images/forest_table.png" width="270" alt="数値表付きのフォレストプロット"></a><br><sub>数値表付きのフォレストプロット</sub></td>
    <td align="center" width="33%"><a href="examples/gallery/kaplan_meier.py"><img src="docs/images/kaplan_meier.png" width="270" alt="Kaplan–Meier 曲線"></a><br><sub>Kaplan–Meier 曲線（シミュレーション）</sub></td>
    <td align="center" width="33%"><a href="examples/gallery/roc.py"><img src="docs/images/roc.png" width="270" alt="ROC 曲線"></a><br><sub>ROC 曲線（シミュレーション）</sub></td>
  </tr>
  <tr>
    <td align="center"><a href="examples/gallery/longitudinal.py"><img src="docs/images/longitudinal.png" width="270" alt="経時変化の推定値"></a><br><sub>時点ごとの平均と 95% CI（シミュレーション）</sub></td>
    <td align="center"><a href="examples/gallery/distribution.py"><img src="docs/images/distribution.png" width="270" alt="分布図"></a><br><sub>全観測値と箱ひげ図（シミュレーション）</sub></td>
    <td align="center"><a href="examples/gallery/heatmap.py"><img src="docs/images/heatmap.png" width="270" alt="相関ヒートマップ"></a><br><sub>相関ヒートマップ（シミュレーション）</sub></td>
  </tr>
  <tr>
    <td align="center" colspan="3"><a href="examples/gallery/multipanel.py"><img src="docs/images/multipanel.png" width="820" alt="三パネルの図"></a><br><sub>パネル a から c までの 2 段幅の図（b と c はシミュレーション）</sub></td>
  </tr>
  <tr>
    <td align="center" colspan="3"><a href="examples/gallery/schematic.py"><img src="docs/images/schematic.png" width="820" alt="研究デザイン図"></a><br><sub>ミリ単位で描いた研究デザイン図</sub></td>
  </tr>
  <tr>
    <td align="center" colspan="3"><a href="examples/gallery/gantt.py"><img src="docs/images/gantt.png" width="640" alt="研究スケジュール"></a><br><sub>研究スケジュール</sub></td>
  </tr>
</table>

## Python API の例

どの例も同じ二行から始まります。ジャーナルプロファイルを読み込んで適用すると、文字サイズ、線の太さ、色が決まり、
PDF と SVG の文字がアウトライン化されずに文字のまま残ります。

```python
from pubfigure.journal import load_profile
from pubfigure.styles import apply_style, mm_to_inch

colors = apply_style(load_profile("nature"))   # returns the semantic palette
```

### 数値表付きのフォレストプロット

データは [`examples/demo/results.csv`](examples/demo/results.csv) で、列は `label`、`estimate`、`lower`、`upper` の四つです。
以下がスクリプトの全体です。

```python
import pandas as pd

from pubfigure.export import export_figure
from pubfigure.journal import load_profile
from pubfigure.plots import forest_table_plot
from pubfigure.qa import require_final_size
from pubfigure.styles import apply_style, mm_to_inch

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

<img src="docs/images/forest_table.png" width="560" alt="数値表付きのフォレストプロット">

`forest_table_plot` は描く前に入力を検査します。どの行も lower ≤ estimate ≤ upper を満たし、値は有限で、比の指標なら
正でなければなりません。重みの列を加えるには `weights=` を、平均差なら `ratio=False, null=0` を渡します。

### Kaplan–Meier 曲線

`time`、`event`（イベントなら 1、打ち切りなら 0）、`arm` は同じ長さの配列です。

```python
fig, ax = plt.subplots(figsize=(mm_to_inch(89), mm_to_inch(60)))
kaplan_meier_plot(ax, time, event, groups=arm,
                  colors=[colors["control"], colors["intervention"]])
ax.set_xlabel("Months since randomization")
```

<img src="docs/images/kaplan_meier.png" width="420" alt="Kaplan–Meier 曲線">

スクリプト全体：[`examples/gallery/kaplan_meier.py`](examples/gallery/kaplan_meier.py)。曲線は積極限推定値を階段状に描いたものです。
信頼帯と number at risk の表はまだありません。

### ROC 曲線

```python
ax, auc = roc_plot(ax, truth, score, color=colors["intervention"])   # truth is 0 or 1
```

<img src="docs/images/roc.png" width="280" alt="ROC 曲線">

`roc_plot` は軸と台形公式で求めた AUC を返し、凡例に AUC を書き込みます。
スクリプト全体：[`examples/gallery/roc.py`](examples/gallery/roc.py)。

### 時点ごとの推定値

```python
weeks = np.array([0, 2, 4, 8, 12])
for name, slope, color in [("Control", -0.15, colors["control"]),
                           ("Treatment", -0.45, colors["intervention"])]:
    ...  # simulate 60 participants, then the mean and 95% CI half-width at each visit
    longitudinal_plot(ax, weeks, mean, mean - half, mean + half, label=name, color=color)

ax.set(xlabel="Week", ylabel="Symptom score, mean (95% CI)", xticks=weeks)
ax.legend(frameon=False)
```

<img src="docs/images/longitudinal.png" width="420" alt="経時変化の推定値">

スクリプト全体：[`examples/gallery/longitudinal.py`](examples/gallery/longitudinal.py)。

### 分布

箱ひげ図の上に観測値を一つ残らず打ちます。棒と誤差線だけの図と違い、標本の大きさとばらつきがそのまま見えます。

```python
distribution_plot(ax, groups, values,
                  colors=[colors["control"], colors["intervention_secondary"], colors["intervention"]])
ax.set_ylabel("Biomarker level (arbitrary units)")
```

<img src="docs/images/distribution.png" width="340" alt="分布図">

スクリプト全体：[`examples/gallery/distribution.py`](examples/gallery/distribution.py)。

### ヒートマップ

相関係数なら `vmin` と `vmax` を -1 と 1 に固定してください。そうすると白が 0 を表します。

```python
heatmap_plot(ax, corr, row_labels=names, col_labels=names, cmap="RdBu_r", vmin=-1, vmax=1)
```

<img src="docs/images/heatmap.png" width="380" alt="相関ヒートマップ">

スクリプト全体：[`examples/gallery/heatmap.py`](examples/gallery/heatmap.py)。

### マルチパネル図

パネルはふつうの matplotlib の軸です。`label_panels` がプロファイルで決まったサイズの太字 a、b、c を付け、
`run_qa` が書き出したファイルをプロファイルに照らして検査します。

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

<img src="docs/images/multipanel.png" width="100%" alt="三パネルの図">

スクリプト全体：[`examples/gallery/multipanel.py`](examples/gallery/multipanel.py)。

### 研究デザイン図を印刷される幅で検査する

申請書の様式では、180 mm で描いた図を本文幅の 157 mm に縮めて貼ることがよくあり、そのぶん文字も小さくなります。
`mm_canvas` は単位が最終的な図のミリメートルになる軸を作り、`require_final_size(fig, placed_width_mm=157)` は
縮めた後の文字サイズを検査します。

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

<img src="docs/images/schematic.png" width="100%" alt="研究デザイン図">

`box` は中の文字を覚えているので、文字が箱からはみ出すと検査に落ちます。`mini_trend` は y 軸に目盛りのない仮説のスケッチで、
具体的な値をほのめかしません。
スクリプト全体：[`examples/gallery/schematic.py`](examples/gallery/schematic.py)。

### 研究スケジュール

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

<img src="docs/images/gantt.png" width="100%" alt="研究スケジュール">

ここでは一区切りが半年です。罫線は見出し部分だけに引くので、バーの上の文字を横切りません。バー上の文字は、
バーの色とのコントラスト比が 4.5:1 以上になるときだけ白になり、そうでなければ暗い色になります。
スクリプト全体：[`examples/gallery/gantt.py`](examples/gallery/gantt.py)。

### 最終サイズ検査が報告すること

[`examples/gallery/final_size_qa.py`](examples/gallery/final_size_qa.py) はわざと問題を二つ入れた図を作ります。
157 mm で印刷される 5.5 pt の文字と、箱より長い文字です。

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

箱からはみ出した文字は幅に関係なく落ちます。5.5 pt の文字は 180 mm では通りますが、157 mm では 4.8 pt で印刷されるので落ちます。
ほかに、図の端で切れた文字、重なった文字、文字に触れたアイコンも検出し、色相が六つを超えると警告を出します。

### 関数一覧

| モジュール | 関数 |
| --- | --- |
| `pubfigure.plots` | `forest_plot`, `forest_table_plot`, `kaplan_meier_plot`, `roc_plot`, `longitudinal_plot`, `distribution_plot`, `heatmap_plot`, `label_panels`, `gantt_plot` |
| `pubfigure.plots`（schematic） | `mm_canvas`, `box`, `arrow`, `panel_label`, `icon`, `image_panel`, `inset_mm`, `mini_trend` |
| `pubfigure.qa` | `run_qa`（最小文字サイズ、はみ出し、高さ、SVG 文字の編集可否、PDF）、`audit_final_size`、`require_final_size` |
| `pubfigure.journal` | `load_profile("nature" \| "nature_medicine" \| "jama" \| "nejm" \| "generic_biomedical")` |
| `pubfigure.styles` | `apply_style`, `mm_to_inch`, `SEMANTIC_COLORS` |
| `pubfigure.export` | `export_figure(fig, stem)`：PDF、SVG、PNG を保存 |
| `pubfigure.assets` | `IconLibrary`（ライセンスを確認するアイコン集）、`rasterize_svg` |
| `pubfigure.paper` | `run_paper_pipeline`：`pubfigure paper` の Python 版 |

`IconLibrary` は、アイコンごとにファイル、ライセンス、作者、出典を記した一覧ファイル（manifest）を読みます。CC0、MIT、
パブリックドメイン以外は拒否し、`used()` は図で実際に使ったアイコンを返すので、出典の記録に残せます。アイコンのファイルは同梱していません。

## 図の契約書

図の契約書（figure contract）は、描く前にその図が示す科学的な主張を書いておく YAML ファイルです。paper パイプラインが図ごとに
一つ書きますが、細かく調整したいときは手で書くこともできます。以下は [`examples/demo/figure.yaml`](examples/demo/figure.yaml) です。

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
pubfigure plan  examples/demo/figure.yaml   # 検証して契約書を表示
pubfigure qa    examples/demo/figure.yaml   # 描画して QA レポートを表示
pubfigure build examples/demo/figure.yaml   # 描画、QA、出典の記録まで保存
```

`build` は `examples/demo/output/` に `fig_demo.pdf`、`.svg`、`.png`、`fig_demo_qa.json`、`fig_demo_provenance.json` を
書き出します。新しい契約書はひな形から始められます。

```bash
pubfigure new fig2 --journal jama --type rct    # fig2.yaml を作成
```

主張の文、研究の種類、投稿先ジャーナル、パネルの `role` か `plot` のどれかが欠けていると検証で落ちます。
`prohibited_encodings` には `truncated_y_axis`、`3d`、`rainbow_colormap`、`barplot_for_continuous_raw_data`、`red_green_only` を書けます。

## ジャーナルプロファイル

| プロファイル | 1 段 / 2 段の幅 (mm) | 最大の高さ (mm) | 文字サイズ | 出典の状態 |
| --- | --- | --- | --- | --- |
| `nature` | 89 / 183 | 170 | 5〜7 pt | 公式ページ、2026-09-19 確認 |
| `nature_medicine` | `nature` を継承、図表は最大 6 点 | 170 | 5〜7 pt | 公式ページ、2026-09-19 確認 |
| `jama` | 88 / 178 | 180 | 7 pt 以上 | 公式ページ 2026-09-19 確認、寸法は内部の既定値 |
| `nejm` | 89 / 178 | 180 | 7 pt 以上 | 一部のみ公式で確認（2026-09-19）、寸法は内部の既定値 |
| `generic_biomedical` | 90 / 180 | 180 | 5 pt 以上 | 内部の既定値 |

[`pubfigure/journal/`](pubfigure/journal) の YAML ファイルには、根拠にした公式 URL と確認した日付が書かれています。
公式ページに制作用の寸法がない場合はプロファイルにそう明記し、数値はジャーナルの要件ではなく控えめに取った既定値として示します。
最終投稿の前には、ジャーナルの最新の投稿規定を確認してください。

## 信頼モデル

自動で計画した図にはすべて `review_required` が付きます。

PubFigure は欠けたデータを作り出さず、知らせずに解析をやり直すこともなく、見つかった結果がすべて本文に入るべきだとも考えません。
推定値と本文に書かれた限界値が、許容誤差の範囲で元の表のただ一行と一致したときだけ `MATCHED` とします。原稿の本文だけから作った図は
レビュー用の候補として扱います。

設計上の判断はすべて次の優先順位で決めます。

**truth > statistical correctness > reproducibility > interpretability > visual hierarchy > journal compliance > aesthetics**

（事実、統計的な正しさ、再現性、解釈のしやすさ、視覚的な階層、ジャーナル規定への適合、見た目の順です。）

## コーディングエージェントと使う

リポジトリにはコーディングエージェント向けの指示が入っています。[`AGENTS.md`](AGENTS.md) と [`CLAUDE.md`](CLAUDE.md) には
十の規則があり（契約書なしに描かない、数値をでっち上げない、描画と QA を終えるまで完了としない、など）、
[`skills/pubfigure/`](skills/pubfigure) は四つの役割プロンプト（図の設計者、懐疑的な統計査読者、グラフィック編集者、修正担当）
を持つエージェントスキルです。`AGENTS.md` を読むエージェントは、このリポジトリで作業するときに規則に従います。
ほかのプロジェクトで Claude Code と使うには、スキルをコピーしてください。

```bash
cp -r skills/pubfigure ~/.claude/skills/
```

次のように頼むとうまくいきます。

| 目的 | プロンプト |
| --- | --- |
| 論文の最初の確認 | `manuscript.docx に Nature Medicine 向けで pubfigure paper を実行し、consistency_report.json の NOT_FOUND の推定値を一つずつ説明して。数値は変えないで。` |
| 描く前の設計 | `skills/pubfigure/prompts/architect.md に従って、Figure 2（主要評価項目のフォレストプロットと Kaplan–Meier 曲線）の図の契約書を書いて。描画コードはまだ書かないで。` |
| 統計の確認 | `skills/pubfigure/prompts/scientific-qa.md の統計査読者として output/paper-demo/fig_auto_01 を確認し、CRITICAL、MAJOR、MINOR に分けて挙げて。` |
| 申請書の様式 | `申請書の様式は図を 157 mm 幅で貼る。fig1.py に placed_width_mm=157 で audit_final_size をかけて、データには触れずに FAIL をすべて直して。` |
| CI での歯止め | `pubfigure paper を --strict で動かす CI のステップを追加して、推定値の転記ミスがあればビルドが失敗するようにして。` |

## 開発

```bash
pytest -q                                  # 単体テストとギャラリーのスクリプト全部
python examples/gallery/make_images.py     # docs/images の画像を作り直す
```

`tests/test_examples.py` がギャラリーのスクリプトと上の実行例をすべて動かすので、この文書のコードは push のたびにテストされます。

## 引用

論文や申請書の図を作るのに PubFigure が役立ったら、引用をお願いします。GitHub の "Cite this repository" ボタンは
[`CITATION.cff`](CITATION.cff) を読みます。

```bibtex
@software{kang_pubfigure,
  author  = {Kang, Sung-Woo},
  title   = {{PubFigure: an agent-friendly compiler for publication-quality biomedical figures}},
  year    = {2026},
  version = {0.5.1},
  url     = {https://github.com/foreverrrree/pubfigure},
  license = {Apache-2.0}
}
```

## ライセンス

Apache License 2.0 です。[`LICENSE`](LICENSE) と [`NOTICE`](NOTICE) を参照してください。

## 謝辞

描く前に図の契約書を書くという規則と、最終的な印刷サイズで文字の大きさと重なりを確かめる習慣は、
[nature-skills](https://github.com/Yuan1z0825/nature-skills)（Apache-2.0）から影響を受けています。
PubFigure にはそのプロジェクトのコードは含まれていません。
