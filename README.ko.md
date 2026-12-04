<div align="center">

# PubFigure

의생명 논문 원고와 결과 파일로 투고용 그림을 만들고,
본문에 적힌 추정치를 원본 표의 행과 하나씩 대조합니다.

[English](README.md) | 한국어 | [简体中文](README.zh-CN.md) | [日本語](README.ja.md)

[![tests](https://github.com/foreverrrree/pubfigure/actions/workflows/tests.yml/badge.svg)](https://github.com/foreverrrree/pubfigure/actions/workflows/tests.yml)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](pyproject.toml)
[![Cite](https://img.shields.io/badge/cite-CITATION.cff-2ea44f.svg)](CITATION.cff)

</div>

> 이 문서는 영문 [README](README.md)의 한국어판입니다. 두 문서의 내용이 다르면 영문을 따릅니다.

<p align="center">
  <img src="docs/images/overview.png" width="100%" alt="PubFigure 처리 과정: 원고와 결과 파일을 읽고, 본문 추정치를 원본 행과 대조하고, 그림 계약서를 쓰고, PDF, SVG, PNG로 그린 뒤 QA를 거쳐 검토로 넘깁니다.">
</p>

PubFigure는 원고(DOCX, PDF, TXT, Markdown)와 그 옆에 있는 결과 표를 함께 읽고, 공저자나 심사자가
직접 확인할 수 있는 그림을 만듭니다. 결과물은 글자를 고칠 수 있는 벡터 PDF와 SVG, 패널마다 무엇을
보여 주고 숫자를 어느 파일에서 가져왔는지 적은 YAML 계약서, QA 보고서, 그리고 Results 절에 나온
효과 추정치 목록입니다. 목록에는 추정치마다 맞아떨어진 원본 행이 함께 적힙니다.

임상 연구와 메타분석 논문(RCT, 코호트, 체계적 문헌고찰과 메타분석, 네트워크 메타분석, 진단 정확도
연구)을 염두에 두고 만들었습니다. 연구계획서나 과제 신청서에 들어가는 연구 설계도와 일정표도 그립니다.

통계 분석은 하지 않습니다. 본문의 숫자를 결과 파일에서 찾지 못하면 그 사실을 보고할 뿐, 숫자를
고치지 않습니다.

위 그림도 PubFigure의 schematic 함수로 그렸고([examples/gallery/overview.py](examples/gallery/overview.py)),
최종 크기 검사를 통과했습니다.

## 목차

- [설치](#설치)
- [빠른 시작: 원고에서 그림까지](#빠른-시작-원고에서-그림까지)
- [갤러리](#갤러리)
- [Python API 예제](#python-api-예제)
- [그림 계약서](#그림-계약서)
- [저널 프로필](#저널-프로필)
- [신뢰 모델](#신뢰-모델)
- [코딩 에이전트와 함께 쓰기](#코딩-에이전트와-함께-쓰기)
- [개발](#개발)
- [인용](#인용)

## 설치

```bash
git clone https://github.com/foreverrrree/pubfigure.git
cd pubfigure
pip install -e ".[dev]"

pubfigure doctor
```

Python 3.10 이상이 필요합니다. `pubfigure doctor`는 실행에 필요한 패키지 일곱 개(matplotlib, numpy,
pandas, PyYAML, python-docx, pypdf, openpyxl)를 확인하고, 모두 불러올 수 있으면 `"overall": "PASS"`를
출력합니다.

schematic에 아이콘을 넣을 때만 시스템 라이브러리 librsvg와 cairo가 필요합니다(Debian과 Ubuntu는
`apt install librsvg2-2`, macOS는 `brew install librsvg`). 나머지 기능은 이 라이브러리 없이 돌아갑니다.

## 빠른 시작: 원고에서 그림까지

```bash
pubfigure paper /path/to/manuscript.docx --journal nature_medicine
```

기본 사용법은 이 한 줄이고, YAML을 직접 쓸 필요는 없습니다. PubFigure는 다음 순서로 일합니다.

1. DOCX, PDF, TXT, Markdown 원고를 읽습니다.
2. 연구 유형을 판별합니다(RCT, 코호트, 체계적 문헌고찰 또는 메타분석, NMA, 진단 연구).
3. Results 절에서 RR, OR, HR, MD, SMD, AUC 추정치와 95% 신뢰구간을 뽑습니다.
4. 원고 옆의 CSV, TSV, XLSX, JSON 결과 파일을 찾고, DOCX 안에 든 표도 꺼냅니다.
5. 열 이름을 보고 표마다 그림 종류를 정합니다(forest, 생존, ROC, 시점별 변화, 분포).
6. 원고의 추정치를 결과 표의 행과 하나씩 대조합니다.
7. 알아본 표마다 그림 계약서 후보를 씁니다.
8. 각 계약서를 PDF, SVG, PNG로 그립니다.
9. 규칙 기반 QA를 돌립니다(글자 크기, 잘림, 치수, SVG 글자 편집 가능 여부, PDF 무결성).
10. 그림 설명(legend) 초안, 출처 기록, 검토 보고서를 씁니다.

### 따라 해 보기

[`examples/paper/`](examples/paper)에는 가상의 원고 하나와 결과 표 하나가 있습니다. 원고에 상대위험도(RR)
세 개가 나오는데, 그중 신뢰구간 상한 하나를 일부러 틀리게 적었습니다. 본문에는 2.64, 표에는 2.46입니다.

```text
examples/paper/
├── manuscript.md              Results: 95% CI가 붙은 RR 세 개, 그중 하나는 오기
└── analysis/
    └── subgroup_effects.csv   subgroup, rr, lower, upper
```

```bash
pubfigure paper examples/paper/manuscript.md --journal nature --output output/paper-demo
```

실행하면 아래와 같은 요약이 나옵니다(일부 생략).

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

`consistency_report.json`에는 본문에서 찾은 추정치가 하나씩 적힙니다.

| 원고의 추정치 | 상태 | 맞은 원본 행 |
| --- | --- | --- |
| RR 1.54, 95% CI 1.31–1.82 | `MATCHED` | `Overall` (0행) |
| RR 1.46, 95% CI 1.22–1.75 | `MATCHED` | `Chemotherapy` (1행) |
| RR 1.72, 95% CI 1.20–2.64 | `NOT_FOUND` | 없음(표에는 1.20–2.46) |

<p align="center">
  <img src="docs/images/paper_fig_auto_01.png" width="380" alt="subgroup_effects.csv에서 자동으로 만든 forest plot">
</p>

위 그림이 `fig_auto_01.png`입니다. 본문이 아니라 표에서 그렸기 때문에 올바른 값 2.46이 들어가 있습니다.
그림 설명 초안(`figure_legend.md`)과 QA 보고서(`qa.json`, 모든 항목 `PASS`)가 함께 나오고, 계약서에는
`review_required`가 붙습니다.

GitHub Actions 같은 자동 빌드에서는 `--strict`를 붙이세요. QA를 통과하지 못한 그림이 있거나 `NOT_FOUND`,
`AMBIGUOUS`인 추정치가 하나라도 있으면 종료 코드 2로 끝납니다.

```bash
pubfigure paper examples/paper/manuscript.md --journal nature --output output/paper-demo --strict
echo $?    # 2
```

### 결과 파일 위치 지정하기

```bash
pubfigure paper manuscript.docx \
  --results analysis/ tables/ supplementary_results.xlsx \
  --journal jama \
  --output pubfigure-paper
```

`--results`를 주지 않으면 원고와 같은 폴더의 파일, 그리고 `analysis`, `analyses`, `results`, `result`,
`tables`, `data`, `outputs`, `output`이라는 이름의 하위 폴더를 뒤집니다.

### 표를 알아보는 방법

열 이름은 대소문자를 가리지 않고, 공백과 하이픈은 밑줄로 바꿔 읽습니다(`CI lower`는 `ci_lower`가
됩니다). 아래 표에서 위쪽 규칙부터 차례로 보고, 처음 맞는 규칙이 그림 종류를 정합니다.

| 그림 | 필요한 열 | 있으면 쓰는 열 |
| --- | --- | --- |
| Forest | estimate, lower, upper | label, weight |
| 생존(Survival) | time, event | group |
| ROC | truth, score | |
| 시점별 변화(Longitudinal) | time, estimate | lower, upper |
| 분포(Distribution) | group, value | |

각 역할로 인식하는 열 이름은 다음과 같습니다.

| 역할 | 열 이름 |
| --- | --- |
| estimate | `estimate`, `effect`, `rr`, `or`, `hr`, `md`, `smd`, `beta`, `coef`, `coefficient` |
| lower | `lower`, `lcl`, `ci_low`, `ci_lower`, `lower_ci`, `lower95`, `ci_l` |
| upper | `upper`, `ucl`, `ci_high`, `ci_upper`, `upper_ci`, `upper95`, `ci_u` |
| label | `label`, `study`, `studies`, `subgroup`, `outcome`, `variable`, `term`, `comparison` (없으면 첫 번째 열) |
| weight | `weight`, `weight_percent`, `weight_pct` |
| time | `time`, `visit`, `week`, `month`, `day`, `followup`, `follow_up` |
| event | `event`, `status`, `death`, `outcome_event` |
| group | `group`, `arm`, `treatment`, `intervention` |
| truth | `truth`, `y_true`, `actual`, `class`, `label_true` |
| score | `score`, `probability`, `risk`, `prediction`, `predicted` |
| value | `value`, `score`, `measurement`, `y` |

추정치 열은 되도록 지표 이름으로 지으세요. `rr`, `or`, `hr`이면 로그 축에 기준선 1, `md`, `smd`이면 선형
축에 기준선 0으로 그립니다. 이름이 그냥 `estimate`이면 비(ratio)로 보고 그리기 때문에, 음수인 평균차가
들어 있으면 검증에서 걸립니다.

### 원고에서 읽어 내는 것

`RR`, `OR`, `HR`, `MD`, `SMD`, `AUC` 뒤에 오는 숫자와, 뒤따르는 `95% CI a–b`가 있으면 그것까지 찾습니다.
두 한계 사이에는 하이픈, en dash, em dash, `to`, 쉼표 중 무엇이 와도 됩니다.

읽는 범위는 Results 절뿐입니다. `Results` 한 단어만 있는 줄에서 시작해 `Discussion`이나 `Conclusion`
줄에서 멈춥니다. Markdown 원고라면 제목을 그냥 한 줄로 쓰거나
[`examples/paper/manuscript.md`](examples/paper/manuscript.md)처럼 아래에 대시 줄을 그으세요.
`## Results`는 제목으로 알아보지 못하고, 그러면 원고 전체를 훑습니다.

추정치가 `MATCHED`가 되려면 같은 지표의 열에서 추정치와 본문에 적힌 신뢰구간 한계가 모두 맞는 행이
정확히 하나여야 합니다. 맞는다고 보는 기준은 절대 오차 0.005 또는 상대 오차 0.5% 이내입니다. 그런
행이 둘 이상이면 `AMBIGUOUS`, 하나도 없으면 `NOT_FOUND`입니다.

알아본 결과 표가 하나도 없으면, 원고에 적힌 추정치만으로 검토용 forest plot을 만들 수 있습니다
(`source_mode: manuscript_claims`). 이 그림은 원본 데이터로 취급하지 않습니다.

### 출력

```text
output/paper-demo/
├── REPORT.md                  무엇을 찾고, 대조하고, 그렸는지
├── summary.json
├── source_manifest.json       원고 SHA-256, 입력 파일, Python과 플랫폼 정보
├── manuscript_claims.json     추정치와 그 주변 문장
├── consistency_report.json    추정치별 MATCHED / AMBIGUOUS / NOT_FOUND
├── result_inventory.json      표마다 판별한 그림 종류와 열 대응
├── manuscript_text.txt
├── _embedded_tables/          DOCX에서 꺼낸 표 (DOCX 입력일 때만)
├── _derived/                  원고에서만 뽑은 추정치 (대체 모드일 때만)
└── fig_auto_01/
    ├── figure.yaml            계약서, review_status: review_required
    ├── figure_legend.md
    ├── fig_auto_01.pdf
    ├── fig_auto_01.svg
    ├── fig_auto_01.png
    └── qa.json
```

## 갤러리

그림을 누르면 그 그림을 그린 스크립트가 열립니다. 스크립트는 저장소 최상위 폴더에서 실행하며,
`output/gallery/`에 PDF, SVG, PNG를 씁니다. *시뮬레이션*이라고 적은 그림은 시드를 고정한 난수
데이터를 써서 배치만 보여 줍니다.

<table>
  <tr>
    <td align="center" width="33%"><a href="examples/gallery/forest_table.py"><img src="docs/images/forest_table.png" width="270" alt="표가 붙은 forest plot"></a><br><sub>표가 붙은 forest plot</sub></td>
    <td align="center" width="33%"><a href="examples/gallery/kaplan_meier.py"><img src="docs/images/kaplan_meier.png" width="270" alt="Kaplan–Meier 곡선"></a><br><sub>Kaplan–Meier 곡선 (시뮬레이션)</sub></td>
    <td align="center" width="33%"><a href="examples/gallery/roc.py"><img src="docs/images/roc.png" width="270" alt="ROC 곡선"></a><br><sub>ROC 곡선 (시뮬레이션)</sub></td>
  </tr>
  <tr>
    <td align="center"><a href="examples/gallery/longitudinal.py"><img src="docs/images/longitudinal.png" width="270" alt="시점별 추정치"></a><br><sub>시점별 평균과 95% CI (시뮬레이션)</sub></td>
    <td align="center"><a href="examples/gallery/distribution.py"><img src="docs/images/distribution.png" width="270" alt="분포 그림"></a><br><sub>관측값 전체와 상자 그림 (시뮬레이션)</sub></td>
    <td align="center"><a href="examples/gallery/heatmap.py"><img src="docs/images/heatmap.png" width="270" alt="상관 열지도"></a><br><sub>상관 열지도 (시뮬레이션)</sub></td>
  </tr>
  <tr>
    <td align="center" colspan="3"><a href="examples/gallery/multipanel.py"><img src="docs/images/multipanel.png" width="820" alt="패널 세 개짜리 그림"></a><br><sub>패널 a~c로 된 두 단 폭 그림 (b, c는 시뮬레이션)</sub></td>
  </tr>
  <tr>
    <td align="center" colspan="3"><a href="examples/gallery/schematic.py"><img src="docs/images/schematic.png" width="820" alt="연구 설계도"></a><br><sub>밀리미터 단위로 그린 연구 설계도</sub></td>
  </tr>
  <tr>
    <td align="center" colspan="3"><a href="examples/gallery/gantt.py"><img src="docs/images/gantt.png" width="640" alt="연구 일정표"></a><br><sub>연구 일정표</sub></td>
  </tr>
</table>

## Python API 예제

모든 예제는 같은 두 줄로 시작합니다. 저널 프로필을 불러와 적용하면 글자 크기, 선 굵기, 색이 정해지고,
PDF와 SVG에서 글자가 글자로 남습니다(윤곽선으로 바뀌지 않습니다).

```python
from pubfigure.journal import load_profile
from pubfigure.styles import apply_style, mm_to_inch

colors = apply_style(load_profile("nature"))   # returns the semantic palette
```

### 결과 표가 붙은 forest plot

데이터는 [`examples/demo/results.csv`](examples/demo/results.csv)이고, 열은 `label`, `estimate`, `lower`,
`upper` 네 개입니다. 아래가 스크립트 전체입니다.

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

<img src="docs/images/forest_table.png" width="560" alt="표가 붙은 forest plot">

`forest_table_plot`은 그리기 전에 입력을 검사합니다. 모든 행이 lower ≤ estimate ≤ upper를 만족해야 하고,
값은 유한해야 하며, 비 지표는 양수여야 합니다. 가중치 열을 넣으려면 `weights=`를, 평균차라면
`ratio=False, null=0`을 넘기세요.

### Kaplan–Meier 곡선

`time`, `event`(사건이면 1, 중도절단이면 0), `arm`은 길이가 같은 배열입니다.

```python
fig, ax = plt.subplots(figsize=(mm_to_inch(89), mm_to_inch(60)))
kaplan_meier_plot(ax, time, event, groups=arm,
                  colors=[colors["control"], colors["intervention"]])
ax.set_xlabel("Months since randomization")
```

<img src="docs/images/kaplan_meier.png" width="420" alt="Kaplan–Meier 곡선">

전체 스크립트: [`examples/gallery/kaplan_meier.py`](examples/gallery/kaplan_meier.py). 곡선은
product-limit 추정치를 계단 모양으로 그린 것입니다. 신뢰대와 위험 대상자 수(number at risk) 표는
아직 없습니다.

### ROC 곡선

```python
ax, auc = roc_plot(ax, truth, score, color=colors["intervention"])   # truth is 0 or 1
```

<img src="docs/images/roc.png" width="280" alt="ROC 곡선">

`roc_plot`은 축과 사다리꼴 공식으로 구한 AUC를 돌려주고, 범례에 AUC를 적습니다.
전체 스크립트: [`examples/gallery/roc.py`](examples/gallery/roc.py).

### 시점별 추정치

```python
weeks = np.array([0, 2, 4, 8, 12])
for name, slope, color in [("Control", -0.15, colors["control"]),
                           ("Treatment", -0.45, colors["intervention"])]:
    ...  # simulate 60 participants, then the mean and 95% CI half-width at each visit
    longitudinal_plot(ax, weeks, mean, mean - half, mean + half, label=name, color=color)

ax.set(xlabel="Week", ylabel="Symptom score, mean (95% CI)", xticks=weeks)
ax.legend(frameon=False)
```

<img src="docs/images/longitudinal.png" width="420" alt="시점별 추정치">

전체 스크립트: [`examples/gallery/longitudinal.py`](examples/gallery/longitudinal.py).

### 분포

상자 그림 위에 관측값을 하나하나 찍습니다. 막대와 오차 막대만 있을 때와 달리 표본 크기와 퍼진 모양이
그대로 보입니다.

```python
distribution_plot(ax, groups, values,
                  colors=[colors["control"], colors["intervention_secondary"], colors["intervention"]])
ax.set_ylabel("Biomarker level (arbitrary units)")
```

<img src="docs/images/distribution.png" width="340" alt="분포 그림">

전체 스크립트: [`examples/gallery/distribution.py`](examples/gallery/distribution.py).

### 열지도

상관계수라면 `vmin`과 `vmax`를 -1과 1로 고정하세요. 그래야 흰색이 0을 뜻합니다.

```python
heatmap_plot(ax, corr, row_labels=names, col_labels=names, cmap="RdBu_r", vmin=-1, vmax=1)
```

<img src="docs/images/heatmap.png" width="380" alt="상관 열지도">

전체 스크립트: [`examples/gallery/heatmap.py`](examples/gallery/heatmap.py).

### 여러 패널로 된 그림

패널은 평범한 matplotlib 축입니다. `label_panels`가 프로필에 정해진 크기로 굵은 a, b, c를 붙이고,
`run_qa`가 내보낸 파일을 프로필 기준으로 검사합니다.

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

<img src="docs/images/multipanel.png" width="100%" alt="패널 세 개짜리 그림">

전체 스크립트: [`examples/gallery/multipanel.py`](examples/gallery/multipanel.py).

### 연구 설계도를 인쇄될 폭에서 검사하기

과제 신청서 서식은 180 mm로 그린 그림을 157 mm 본문 폭에 맞춰 줄이는 일이 흔하고, 그러면 글자도 같이
작아집니다. `mm_canvas`는 단위가 최종 그림의 밀리미터인 축을 만들어 주고,
`require_final_size(fig, placed_width_mm=157)`은 그만큼 줄인 뒤의 글자 크기를 검사합니다.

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

<img src="docs/images/schematic.png" width="100%" alt="연구 설계도">

`box`는 안에 든 글자를 기억해 두므로, 글자가 상자 밖으로 넘치면 검사에서 실패합니다. `mini_trend`는
y축 눈금이 없는 가설 스케치라서 실제 값을 암시하지 않습니다.
전체 스크립트: [`examples/gallery/schematic.py`](examples/gallery/schematic.py).

### 연구 일정표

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

<img src="docs/images/gantt.png" width="100%" alt="연구 일정표">

여기서 기간 한 칸은 반년입니다. 격자선은 머리 부분에만 그어서 막대 위 글자를 가로지르지 않습니다.
막대 위 글자는 막대 색과의 명암비가 4.5:1 이상일 때만 흰색이 되고, 아니면 어두운 색이 됩니다.
전체 스크립트: [`examples/gallery/gantt.py`](examples/gallery/gantt.py).

### 최종 크기 검사가 보고하는 것

[`examples/gallery/final_size_qa.py`](examples/gallery/final_size_qa.py)는 일부러 문제 두 개를 넣은 그림을
만듭니다. 157 mm로 인쇄될 5.5 pt 글자, 그리고 상자보다 긴 글자입니다.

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

상자를 넘친 글자는 폭과 상관없이 실패합니다. 5.5 pt 글자는 180 mm에서는 통과하지만 157 mm에서는
4.8 pt로 찍혀서 실패합니다. 이 밖에 그림 가장자리에서 잘린 글자, 서로 겹친 글자, 글자에 닿은 아이콘도
잡아내고, 색조가 여섯 가지를 넘으면 경고합니다.

### 함수 목록

| 모듈 | 함수 |
| --- | --- |
| `pubfigure.plots` | `forest_plot`, `forest_table_plot`, `kaplan_meier_plot`, `roc_plot`, `longitudinal_plot`, `distribution_plot`, `heatmap_plot`, `label_panels`, `gantt_plot` |
| `pubfigure.plots` (schematic) | `mm_canvas`, `box`, `arrow`, `panel_label`, `icon`, `image_panel`, `inset_mm`, `mini_trend` |
| `pubfigure.qa` | `run_qa` (최소 글자 크기, 잘림, 높이, SVG 글자 편집 가능 여부, PDF), `audit_final_size`, `require_final_size` |
| `pubfigure.journal` | `load_profile("nature" \| "nature_medicine" \| "jama" \| "nejm" \| "generic_biomedical")` |
| `pubfigure.styles` | `apply_style`, `mm_to_inch`, `SEMANTIC_COLORS` |
| `pubfigure.export` | `export_figure(fig, stem)`: PDF, SVG, PNG 저장 |
| `pubfigure.assets` | `IconLibrary` (라이선스를 확인하는 아이콘 목록), `rasterize_svg` |
| `pubfigure.paper` | `run_paper_pipeline`: `pubfigure paper`의 Python 버전 |

`IconLibrary`는 아이콘마다 파일, 라이선스, 저작자, 출처를 적은 목록 파일(manifest)을 읽습니다. CC0, MIT,
퍼블릭 도메인이 아니면 거부하고, `used()`는 그림에 실제로 쓴 아이콘을 돌려주어 출처 기록에 남길 수 있게
합니다. 아이콘 파일은 저장소에 들어 있지 않습니다.

## 그림 계약서

그림 계약서(figure contract)는 그리기 전에 그 그림이 보여 줄 과학적 주장을 적어 두는 YAML 파일입니다.
paper 파이프라인이 그림마다 하나씩 써 주고, 세밀하게 조정하고 싶으면 직접 써도 됩니다. 아래는
[`examples/demo/figure.yaml`](examples/demo/figure.yaml)입니다.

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
pubfigure plan  examples/demo/figure.yaml   # 검증하고 계약서를 출력
pubfigure qa    examples/demo/figure.yaml   # 렌더링하고 QA 보고서를 출력
pubfigure build examples/demo/figure.yaml   # 렌더링, QA, 출처 기록 저장까지
```

`build`는 `examples/demo/output/` 아래에 `fig_demo.pdf`, `.svg`, `.png`, `fig_demo_qa.json`,
`fig_demo_provenance.json`을 씁니다. 새 계약서는 틀에서 시작할 수 있습니다.

```bash
pubfigure new fig2 --journal jama --type rct    # fig2.yaml 생성
```

주장 문장, 연구 유형, 대상 저널, 패널의 `role`이나 `plot` 중 하나라도 빠지면 검증에서 실패합니다.
`prohibited_encodings`에는 `truncated_y_axis`, `3d`, `rainbow_colormap`, `barplot_for_continuous_raw_data`,
`red_green_only`를 쓸 수 있습니다.

## 저널 프로필

| 프로필 | 1단 / 2단 폭 (mm) | 최대 높이 (mm) | 글자 크기 | 출처 상태 |
| --- | --- | --- | --- | --- |
| `nature` | 89 / 183 | 170 | 5~7 pt | 공식 페이지, 2026-09-19 확인 |
| `nature_medicine` | `nature`를 따름, 그림과 표 최대 6개 | 170 | 5~7 pt | 공식 페이지, 2026-09-19 확인 |
| `jama` | 88 / 178 | 180 | 7 pt 이상 | 공식 페이지 2026-09-19 확인, 치수는 내부 기본값 |
| `nejm` | 89 / 178 | 180 | 7 pt 이상 | 일부만 공식 확인(2026-09-19), 치수는 내부 기본값 |
| `generic_biomedical` | 90 / 180 | 180 | 5 pt 이상 | 내부 기본값 |

[`pubfigure/journal/`](pubfigure/journal)의 YAML 파일마다 근거로 삼은 공식 URL과 확인한 날짜가 적혀
있습니다. 공식 페이지에 제작용 치수가 없으면 프로필에 그렇게 밝히고, 숫자는 저널 요구 사항이 아니라
보수적으로 잡은 기본값으로 표시합니다. 최종 투고 전에는 저널의 현재 투고 규정을 다시 확인하세요.

## 신뢰 모델

자동으로 계획한 그림에는 모두 `review_required`가 붙습니다.

PubFigure는 빠진 데이터를 만들어 내지 않고, 알리지 않은 채 분석을 다시 계산하지 않으며, 찾아낸 결과가
모두 본문에 들어가야 한다고 가정하지도 않습니다. 추정치와 본문에 적힌 신뢰구간 한계가 원본 표의 한
행과 허용 오차 안에서 맞을 때만 `MATCHED`로 표시합니다. 원고 본문만으로 만든 그림은 검토용 후보로
표시합니다.

설계를 결정할 때마다 적용하는 우선순위는 다음과 같습니다.

**truth > statistical correctness > reproducibility > interpretability > visual hierarchy > journal compliance > aesthetics**

(사실, 통계적 정확성, 재현성, 해석 가능성, 시각적 위계, 저널 규정 준수, 미적 완성도의 순서입니다.)

## 코딩 에이전트와 함께 쓰기

저장소에는 코딩 에이전트용 지침이 들어 있습니다. [`AGENTS.md`](AGENTS.md)와 [`CLAUDE.md`](CLAUDE.md)에
규칙 열 개가 있고(계약서 없이 그리지 않는다, 숫자를 지어내지 않는다, 렌더링과 QA를 마치기 전에는 끝났다고
하지 않는다 등), [`skills/pubfigure/`](skills/pubfigure)는 역할 프롬프트 네 개(그림 설계자, 깐깐한 통계
심사자, 그래픽 편집자, 수정 담당)를 담은 에이전트 스킬입니다. `AGENTS.md`를 읽는 에이전트는 이 저장소에서
일할 때 규칙을 자동으로 따릅니다. 다른 프로젝트에서 Claude Code로 쓰려면 스킬을 복사하세요.

```bash
cp -r skills/pubfigure ~/.claude/skills/
```

이런 식으로 요청하면 잘 통합니다.

| 목적 | 프롬프트 |
| --- | --- |
| 논문 첫 점검 | `manuscript.docx에 Nature Medicine 기준으로 pubfigure paper를 돌리고, consistency_report.json에서 NOT_FOUND인 추정치를 하나씩 설명해 줘. 숫자는 고치지 마.` |
| 그리기 전에 설계 | `skills/pubfigure/prompts/architect.md를 따라 Figure 2(주요 결과 forest plot과 Kaplan–Meier 곡선)의 그림 계약서를 써 줘. 그리는 코드는 아직 쓰지 마.` |
| 통계 검토 | `skills/pubfigure/prompts/scientific-qa.md의 통계 심사자 역할로 output/paper-demo/fig_auto_01을 검토하고, CRITICAL, MAJOR, MINOR로 나눠 적어 줘.` |
| 과제 신청서 서식 | `신청서 서식이 그림을 157 mm 폭으로 넣어. fig1.py에 placed_width_mm=157로 audit_final_size를 돌리고, 데이터는 건드리지 말고 FAIL을 모두 고쳐 줘.` |
| 자동 빌드 관문 | `pubfigure paper를 --strict로 돌리는 CI 단계를 추가해서, 추정치를 잘못 옮겨 적으면 빌드가 실패하게 해 줘.` |

## 개발

```bash
pytest -q                                  # 단위 테스트와 갤러리 스크립트 전체
python examples/gallery/make_images.py     # docs/images의 그림 다시 만들기
```

`tests/test_examples.py`가 갤러리 스크립트와 따라 해 보기 예제를 모두 실행하므로, 이 문서의 코드는 push할
때마다 테스트됩니다.

## 인용

논문이나 과제 신청서의 그림을 만드는 데 PubFigure가 도움이 되었다면 인용해 주세요. GitHub의
"Cite this repository" 버튼은 [`CITATION.cff`](CITATION.cff)를 읽습니다.

```bibtex
@software{kang_pubfigure,
  author  = {Kang, Sung-Woo},
  title   = {{PubFigure: an agent-friendly compiler for publication-quality biomedical figures}},
  year    = {2026},
  version = {0.5.0},
  url     = {https://github.com/foreverrrree/pubfigure},
  license = {Apache-2.0}
}
```

## 라이선스

Apache License 2.0입니다. [`LICENSE`](LICENSE)와 [`NOTICE`](NOTICE)를 보세요.

## 감사의 글

그리기 전에 그림 계약서를 먼저 쓰는 규칙, 그리고 최종 인쇄 크기에서 글자 크기와 겹침을 확인하는 습관은
[nature-skills](https://github.com/Yuan1z0825/nature-skills)(Apache-2.0)에서 영향을 받았습니다. PubFigure에는
그 프로젝트의 코드가 들어 있지 않습니다.
