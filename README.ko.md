<div align="center">

# EviFig

의생명 논문 원고와 결과 파일로 투고용 그림을 만들고,
본문에 적힌 추정치를 원본 표의 행과 하나씩 대조합니다.

[English](README.md) | 한국어 | [简体中文](README.zh-CN.md) | [日本語](README.ja.md)

[![tests](https://github.com/foreverrrree/evifig/actions/workflows/tests.yml/badge.svg)](https://github.com/foreverrrree/evifig/actions/workflows/tests.yml)
[![PyPI](https://img.shields.io/pypi/v/evifig.svg)](https://pypi.org/project/evifig/)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](pyproject.toml)
[![Cite](https://img.shields.io/badge/cite-CITATION.cff-2ea44f.svg)](CITATION.cff)

</div>

> 이 문서는 영문 [README](README.md)의 한국어판입니다. 두 문서의 내용이 다르면 영문을 따릅니다.

<p align="center">
  <img src="docs/images/overview.png" width="100%" alt="EviFig 처리 과정: 원고와 결과 파일을 읽고, 본문 추정치를 원본 행과 대조하고, 그림 계약서를 쓰고, PDF, SVG, PNG로 그린 뒤 QA를 거쳐 검토로 넘깁니다.">
</p>

EviFig는 원고(DOCX, PDF, TXT, Markdown)와 그 옆에 있는 결과 표를 함께 읽고, 공저자나 심사자가
직접 확인할 수 있는 그림을 만듭니다. 결과물은 글자를 고칠 수 있는 벡터 PDF와 SVG, 패널마다 무엇을
보여 주고 숫자를 어느 파일에서 가져왔는지 적은 YAML 계약서, QA 보고서, 그리고 Results 절에 나온
효과 추정치 목록입니다. 목록에는 추정치마다 맞아떨어진 원본 행이 함께 적힙니다.

임상 연구와 메타분석 논문(RCT, 코호트, 체계적 문헌고찰과 메타분석, 네트워크 메타분석, 진단 정확도
연구)을 염두에 두고 만들었습니다. 연구계획서나 과제 신청서에 들어가는 연구 설계도와 일정표도 그립니다.

통계 분석은 하지 않습니다. 본문의 숫자를 결과 파일에서 찾지 못하면 그 사실을 보고할 뿐, 숫자를
고치지 않습니다.

같은 패키지에 임상 논문에서 자주 쓰는 그림을 그리는 함수 32개가 들어 있습니다. 위험 대상자 수 표가 붙은
Kaplan–Meier 곡선부터 비뚤림 위험 그림, funnel plot, 보정 곡선과 의사결정 곡선, volcano plot, 그리고
숫자가 맞지 않으면 그리기를 거부하는 PRISMA와 CONSORT 흐름도까지 있습니다.

위 그림도 EviFig의 schematic 함수로 그렸고([examples/gallery/overview.py](examples/gallery/overview.py)),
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
pip install evifig
evifig doctor
```

EviFig 자체를 고치려면 저장소를 내려받아 설치합니다.

```bash
git clone https://github.com/foreverrrree/evifig.git
cd evifig
pip install -e ".[dev]"
```

Python 3.10 이상이 필요합니다. `evifig doctor`는 실행에 필요한 패키지 일곱 개(matplotlib, numpy,
pandas, PyYAML, python-docx, pypdf, openpyxl)를 확인하고, 모두 불러올 수 있으면 `"overall": "PASS"`를
출력합니다.

schematic에 아이콘을 넣을 때만 시스템 라이브러리 librsvg와 cairo가 필요합니다(Debian과 Ubuntu는
`apt install librsvg2-2`, macOS는 `brew install librsvg`). 나머지 기능은 이 라이브러리 없이 돌아갑니다.

## 빠른 시작: 원고에서 그림까지

```bash
evifig paper /path/to/manuscript.docx --journal nature_medicine
```

기본 사용법은 이 한 줄이고, YAML을 직접 쓸 필요는 없습니다. EviFig는 다음 순서로 일합니다.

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
evifig paper examples/paper/manuscript.md --journal nature --output output/paper-demo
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
evifig paper examples/paper/manuscript.md --journal nature --output output/paper-demo --strict
echo $?    # 2
```

### 결과 파일 위치 지정하기

```bash
evifig paper manuscript.docx \
  --results analysis/ tables/ supplementary_results.xlsx \
  --journal jama \
  --output evifig-paper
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

읽는 범위는 Results 절뿐입니다. `Results` 제목에서 시작해 `Discussion`이나 `Conclusion` 제목에서 멈춥니다.
제목은 그 단어 하나만 있는 줄, `## Results` 같은 Markdown 제목,
[`examples/paper/manuscript.md`](examples/paper/manuscript.md)처럼 아래에 대시 줄을 그은 줄 모두 알아봅니다.
이런 제목이 없으면 원고 전체를 훑습니다.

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

그림을 누르면 그 그림을 그린 스크립트가 열립니다. 스크립트는 저장소 최상위 폴더에서 실행하며, 최종 크기
검사를 통과해야 `output/gallery/`에 PDF, SVG, PNG를 저장합니다. *시뮬레이션*이라고 적은 그림은 시드를
고정한 난수 데이터를 쓰고, *예시*라고 적은 숫자와 판정은 지어낸 것입니다. 둘 다 배치만 보여 줍니다.

### 체계적 문헌고찰과 메타분석

<table>
  <tr>
    <td align="center" width="33%"><a href="examples/gallery/forest_table.py"><img src="docs/images/forest_table.png" width="270" alt="표가 붙은 forest plot"></a><br><sub>표가 붙은 forest plot</sub></td>
    <td align="center" width="33%"><a href="examples/gallery/funnel.py"><img src="docs/images/funnel.png" width="270" alt="Funnel plot"></a><br><sub>유의성 등고선을 넣은 funnel plot (시뮬레이션)</sub></td>
    <td align="center" width="33%"><a href="examples/gallery/network.py"><img src="docs/images/network.png" width="270" alt="네트워크 그림"></a><br><sub>비교 네트워크 (예시)</sub></td>
  </tr>
  <tr>
    <td align="center" colspan="3"><a href="examples/gallery/rob_traffic_light.py"><img src="docs/images/rob_traffic_light.png" width="560" alt="비뚤림 위험 신호등 그림"></a><br><sub>RoB 2 비뚤림 위험 신호등 그림 (예시)</sub></td>
  </tr>
  <tr>
    <td align="center" colspan="3"><a href="examples/gallery/rob_summary.py"><img src="docs/images/rob_summary.png" width="640" alt="비뚤림 위험 요약"></a><br><sub>영역별 비뚤림 위험 (예시)</sub></td>
  </tr>
  <tr>
    <td align="center" colspan="3"><a href="examples/gallery/prisma.py"><img src="docs/images/prisma.png" width="820" alt="PRISMA 2020 흐름도"></a><br><sub>PRISMA 2020 흐름도 (예시 숫자)</sub></td>
  </tr>
</table>

### 임상시험과 코호트

<table>
  <tr>
    <td align="center" width="33%"><a href="examples/gallery/kaplan_meier.py"><img src="docs/images/kaplan_meier.png" width="270" alt="Kaplan–Meier 곡선"></a><br><sub>Kaplan–Meier 곡선 (시뮬레이션)</sub></td>
    <td align="center" width="33%"><a href="examples/gallery/km_risk_table.py"><img src="docs/images/km_risk_table.png" width="270" alt="위험 대상자 수가 붙은 Kaplan–Meier 곡선"></a><br><sub>95% 신뢰대, 중도절단 표시, 위험 대상자 수 (시뮬레이션)</sub></td>
    <td align="center" width="33%"><a href="examples/gallery/cumulative_incidence.py"><img src="docs/images/cumulative_incidence.png" width="270" alt="누적 발생률"></a><br><sub>경쟁 사건이 있을 때의 누적 발생률 (시뮬레이션)</sub></td>
  </tr>
  <tr>
    <td align="center"><a href="examples/gallery/waterfall.py"><img src="docs/images/waterfall.png" width="270" alt="Waterfall plot"></a><br><sub>RECIST 반응별 waterfall plot (시뮬레이션)</sub></td>
    <td align="center"><a href="examples/gallery/swimmer.py"><img src="docs/images/swimmer.png" width="270" alt="Swimmer plot"></a><br><sub>Swimmer plot (시뮬레이션)</sub></td>
    <td align="center"><a href="examples/gallery/longitudinal.py"><img src="docs/images/longitudinal.png" width="270" alt="시점별 추정치"></a><br><sub>시점별 평균과 95% CI (시뮬레이션)</sub></td>
  </tr>
  <tr>
    <td align="center" colspan="3"><a href="examples/gallery/consort.py"><img src="docs/images/consort.png" width="640" alt="CONSORT 2010 흐름도"></a><br><sub>CONSORT 2010 흐름도 (예시 숫자)</sub></td>
  </tr>
</table>

### 연속형 결과와 범주형 결과

<table>
  <tr>
    <td align="center" width="33%"><a href="examples/gallery/mean_error.py"><img src="docs/images/mean_error.png" width="270" alt="평균과 신뢰구간을 표시한 점 그림"></a><br><sub>관측값 전체, 평균, 95% CI (시뮬레이션)</sub></td>
    <td align="center" width="33%"><a href="examples/gallery/distribution.py"><img src="docs/images/distribution.png" width="270" alt="분포 그림"></a><br><sub>관측값 전체와 상자 그림 (시뮬레이션)</sub></td>
    <td align="center" width="33%"><a href="examples/gallery/violin.py"><img src="docs/images/violin.png" width="270" alt="바이올린 그림"></a><br><sub>중앙값과 사분위수를 표시한 바이올린 그림 (시뮬레이션)</sub></td>
  </tr>
  <tr>
    <td align="center"><a href="examples/gallery/paired.py"><img src="docs/images/paired.png" width="270" alt="짝지은 측정 그림"></a><br><sub>짝지은 측정값 (시뮬레이션)</sub></td>
    <td align="center"><a href="examples/gallery/spaghetti.py"><img src="docs/images/spaghetti.png" width="270" alt="Spaghetti plot"></a><br><sub>개인별 궤적과 군별 평균 (시뮬레이션)</sub></td>
    <td align="center"><a href="examples/gallery/histogram.py"><img src="docs/images/histogram.png" width="270" alt="히스토그램"></a><br><sub>겹쳐 그린 히스토그램 (시뮬레이션)</sub></td>
  </tr>
  <tr>
    <td align="center"><a href="examples/gallery/grouped_bar.py"><img src="docs/images/grouped_bar.png" width="270" alt="묶음 막대그래프"></a><br><sub>백분율과 Wilson 95% CI (시뮬레이션)</sub></td>
    <td align="center" colspan="2"><a href="examples/gallery/stacked_bar.py"><img src="docs/images/stacked_bar.png" width="560" alt="누적 막대그래프"></a><br><sub>Likert 응답, 100% 누적 (시뮬레이션)</sub></td>
  </tr>
</table>

### 일치도, 예측 모형, 오믹스

<table>
  <tr>
    <td align="center" width="33%"><a href="examples/gallery/correlation.py"><img src="docs/images/correlation.png" width="270" alt="상관 그림"></a><br><sub>최소제곱 직선을 넣은 상관 그림 (시뮬레이션)</sub></td>
    <td align="center" width="33%"><a href="examples/gallery/bland_altman.py"><img src="docs/images/bland_altman.png" width="270" alt="Bland–Altman 그림"></a><br><sub>Bland–Altman 일치도 (시뮬레이션)</sub></td>
    <td align="center" width="33%"><a href="examples/gallery/heatmap.py"><img src="docs/images/heatmap.png" width="270" alt="상관 열지도"></a><br><sub>값을 적은 상관 열지도 (시뮬레이션)</sub></td>
  </tr>
  <tr>
    <td align="center"><a href="examples/gallery/roc.py"><img src="docs/images/roc.png" width="270" alt="ROC 곡선"></a><br><sub>ROC 곡선 (시뮬레이션)</sub></td>
    <td align="center"><a href="examples/gallery/pr_curve.py"><img src="docs/images/pr_curve.png" width="270" alt="정밀도-재현율 곡선"></a><br><sub>정밀도-재현율 곡선 (시뮬레이션)</sub></td>
    <td align="center"><a href="examples/gallery/calibration.py"><img src="docs/images/calibration.png" width="270" alt="보정 그림"></a><br><sub>위험 십분위수별 보정 (시뮬레이션)</sub></td>
  </tr>
  <tr>
    <td align="center"><a href="examples/gallery/decision_curve.py"><img src="docs/images/decision_curve.png" width="270" alt="의사결정 곡선"></a><br><sub>의사결정 곡선 분석 (시뮬레이션)</sub></td>
    <td align="center"><a href="examples/gallery/volcano.py"><img src="docs/images/volcano.png" width="270" alt="Volcano plot"></a><br><sub>유의한 유전자에 이름을 붙인 volcano plot (시뮬레이션)</sub></td>
    <td></td>
  </tr>
  <tr>
    <td align="center" colspan="3"><a href="examples/gallery/manhattan.py"><img src="docs/images/manhattan.png" width="820" alt="Manhattan plot"></a><br><sub>Manhattan plot (시뮬레이션)</sub></td>
  </tr>
</table>

### 여러 패널로 된 그림과 도식

<table>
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
from evifig.journal import load_profile
from evifig.styles import apply_style, mm_to_inch

colors = apply_style(load_profile("nature"))   # returns the semantic palette
```

### 결과 표가 붙은 forest plot

데이터는 [`examples/demo/results.csv`](examples/demo/results.csv)이고, 열은 `label`, `estimate`, `lower`,
`upper` 네 개입니다. 아래가 스크립트 전체입니다.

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

<img src="docs/images/forest_table.png" width="560" alt="표가 붙은 forest plot">

`forest_table_plot`은 그리기 전에 입력을 검사합니다. 모든 행이 lower ≤ estimate ≤ upper를 만족해야 하고,
값은 유한해야 하며, 비 지표는 양수여야 합니다. 가중치 열을 넣으려면 `weights=`를, 평균차라면
`ratio=False, null=0`을 넘기세요.

### 위험 대상자 수 표가 붙은 Kaplan–Meier 곡선

`time`, `event`(사건이면 1, 중도절단이면 0), `arm`은 길이가 같은 배열입니다.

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

<img src="docs/images/km_risk_table.png" width="420" alt="위험 대상자 수가 붙은 Kaplan–Meier 곡선">

`ci=True`는 시점별 95% 신뢰대를 칠합니다(log(−log) 척도에서 Greenwood 분산을 쓰므로 0과 1 사이를
벗어나지 않습니다). `censor_marks=True`는 중도절단 시점마다 눈금을 찍고, `number_at_risk_table`은 위
곡선의 x 눈금마다 아직 위험에 노출된 사람 수를 셉니다. 다른 사건(흔히 사망)이 먼저 일어나 관심 사건이
더는 일어날 수 없게 되면 1 − KM은 발생률을 부풀립니다. 이때는 `cumulative_incidence_plot`을 쓰세요. 사건
코드 0(중도절단), 1, 2를 받아 Aalen–Johansen 추정치를 그립니다. 전체 스크립트:
[`kaplan_meier.py`](examples/gallery/kaplan_meier.py),
[`km_risk_table.py`](examples/gallery/km_risk_table.py),
[`cumulative_incidence.py`](examples/gallery/cumulative_incidence.py).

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

상관계수라면 `vmin`과 `vmax`를 -1과 1로 고정하세요. 그래야 흰색이 0을 뜻합니다. `annotate=True`는 칸마다
값을 적는데, 칸 색에 따라 검은 글자와 흰 글자 중 하나를 고릅니다. `mask`는 반복되는 삼각형을 가립니다.

```python
upper = np.triu(np.ones_like(corr, dtype=bool), k=1)
heatmap_plot(ax, corr, row_labels=names, col_labels=names, cmap="RdBu_r", vmin=-1, vmax=1,
             annotate=True, mask=upper, colorbar_label="Pearson r")
```

<img src="docs/images/heatmap.png" width="380" alt="상관 열지도">

전체 스크립트: [`examples/gallery/heatmap.py`](examples/gallery/heatmap.py).

### 비뚤림 위험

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

<img src="docs/images/rob_traffic_light.png" width="560" alt="비뚤림 위험 신호등 그림">

`tool`은 `"rob2"`, `"robins-i"`, `"rob1"`(초기 Cochrane 도구), `"quadas2"` 중 하나입니다. 도구에 따라
영역 이름과 쓸 수 있는 판정이 정해지므로, RoB 2 표에 "Serious" 같은 ROBINS-I 판정이 들어 있으면 그대로
그리지 않고 오류를 냅니다. 대소문자는 가리지 않습니다. 원마다 색과 함께 기호(+, −, ×, !, ?)가 들어가서
흑백으로 인쇄해도 읽힙니다. 신호등 그림은 밀리미터 단위로 배치되고 연구 이름 길이에 맞춰 크기가
정해집니다. 갤러리의 시험 여덟 개는 오른쪽 영역 설명까지 넣어 폭이 119 mm입니다. `rob_summary_plot`은
같은 표를 받고, `weights=`로 연구마다 가중치(예: 메타분석 가중치)를 줄 수 있습니다.

### 숫자를 검사하는 PRISMA, CONSORT 흐름도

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

<img src="docs/images/prisma.png" width="100%" alt="PRISMA 2020 흐름도">

`prisma_flow`는 그리기 전에 검색된 레코드 수에서 제거된 레코드 수를 뺀 값이 선별한 레코드 수와 같은지
확인하고, 같은 방식으로 포함된 연구의 보고서까지 내려가며 검사합니다. 선별한 레코드 수에 1,441을 넣으면
다음 상자도 맞지 않게 되어, 그림 대신 이런 오류가 납니다.

```text
ValueError: flow diagram counts do not add up:
  records screened: 1,441 but 1,440 expected
  reports sought for retrieval: 138 but 139 expected
```

`strict=False`를 주면 그래도 그림을 그리고 문제 목록을 돌려줍니다. 상자 크기는 글자에 맞춰지고, 그림이
`max_width_mm`(기본 183 mm)에 들어갈 때까지 긴 줄을 줄바꿈합니다. `consort_flow`는 무작위배정 임상시험에
같은 검사를 합니다. 적격성을 평가한 수에서 제외한 수를 빼면 무작위배정한 수가 되어야 하고, 군별 인원을
더하면 무작위배정한 수가 되어야 하며, 군마다 분석한 수와 분석에서 제외한 수를 더하면 배정한 수가 되어야
합니다. 전체 스크립트: [`prisma.py`](examples/gallery/prisma.py),
[`consort.py`](examples/gallery/consort.py).

### Funnel plot

```python
funnel_plot(ax, rr, se, ratio=True, contours=True, xlabel="Risk ratio")
```

<img src="docs/images/funnel.png" width="400" alt="Funnel plot">

비 지표는 추정치를 원래 척도로 넣고, 표준오차는 메타분석 소프트웨어가 보고하는 대로 로그 비의 표준오차를
넣습니다. `pooled=`에는 메타분석에서 얻은 통합 추정치를 넘기세요. 넘기지 않으면 역분산 고정효과 추정치를
쓰고 `pooled_source`와 함께 돌려주므로, 범례에 삼각형의 중심이 무엇인지 적을 수 있습니다.
`contours=True`는 연구 하나가 P < 0.10, 0.05, 0.01에 이르는 영역을 칠합니다.

### 예측 모형

```python
calibration_plot(ax1, outcome, predicted, bins=10)
decision_curve_plot(ax2, outcome, {"Full model": predicted, "Simple score": weaker})
pr_curve_plot(ax3, truth, {"Model A": score_a, "Model B": score_b})
```

<img src="docs/images/calibration.png" width="300" alt="보정 그림"> <img src="docs/images/decision_curve.png" width="420" alt="의사결정 곡선">

보정 그림은 환자를 예측 위험의 십분위수로 묶고, 관찰된 비율을 Wilson 95% 구간과 함께 보여 줍니다. 회색
띠는 예측 위험의 분포이고, Brier 점수는 그림 안에 적힙니다. 의사결정 곡선은 순이익 TP/n − FP/n × pt/(1 −
pt)를 모두 치료하는 경우, 아무도 치료하지 않는 경우와 비교합니다. 평균 정밀도(average precision)는
scikit-learn과 같은 정의를 쓰고, 점수에 동점이 있어도 두 값이 같은지 테스트로 확인합니다.

### 이름표가 겹치지 않는 volcano plot

```python
fig = plt.figure(figsize=(mm_to_inch(89), mm_to_inch(75)))
ax = fig.add_axes([0.14, 0.13, 0.82, 0.74])       # lay out first, then label
out = volcano_plot(ax, log2fc, p, labels=names, fc_threshold=1.0, p_threshold=1e-4,
                   label_top=10)
print(out["up"], out["down"], out["skipped"])     # skipped: labels with no free spot
```

<img src="docs/images/volcano.png" width="400" alt="Volcano plot">

이름표는 점 주변에서 처음 찾은 빈자리에 놓입니다. 자리가 없는 이름표는 다른 이름표 위에 겹쳐 그리지 않고
빼서 `skipped`에 담습니다. 나중에 축을 옮기면 간격이 달라지므로 배치를 먼저 정한 뒤 호출하세요.
`manhattan_plot`은 염색체가 `chr10`으로 적혀 있든 `10`으로 적혀 있든 1부터 22, X, Y, MT 순서로 놓고,
겹칠 염색체 이름은 숨깁니다.

갤러리의 나머지 그림(평균 점 그림, 짝지은 선, 바이올린, 히스토그램, spaghetti plot, 묶음 막대와 누적
막대, 상관, Bland–Altman, waterfall, swimmer, 네트워크)도 위 함수들처럼 `ax`를 먼저, 데이터 배열을
그다음에 받습니다. 갤러리 스크립트는 하나하나가 그대로 실행되는 완전한 프로그램입니다.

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
| `evifig.plots` (효과 추정과 문헌고찰) | `forest_plot`, `forest_table_plot`, `funnel_plot`, `network_plot`, `rob_traffic_light_plot`, `rob_summary_plot`, `prisma_flow`, `consort_flow` |
| `evifig.plots` (생존 분석) | `kaplan_meier_plot`, `number_at_risk_table`, `cumulative_incidence_plot`, `km_table`, `cumulative_incidence` |
| `evifig.plots` (군 비교) | `mean_error_plot`, `distribution_plot`, `violin_plot`, `paired_plot`, `histogram_plot`, `longitudinal_plot`, `spaghetti_plot`, `grouped_bar_plot`, `stacked_bar_plot` |
| `evifig.plots` (연관성) | `correlation_plot`, `bland_altman_plot`, `heatmap_plot` |
| `evifig.plots` (진단과 예측) | `roc_plot`, `pr_curve_plot`, `calibration_plot`, `decision_curve_plot`, `pr_curve`, `calibration_table`, `net_benefit` |
| `evifig.plots` (종양학과 오믹스) | `waterfall_plot`, `swimmer_plot`, `volcano_plot`, `manhattan_plot` |
| `evifig.plots` (배치) | `label_panels`, `place_labels`, `gantt_plot`, `mean_interval`, `wilson_interval` |
| `evifig.plots` (schematic) | `mm_canvas`, `box`, `arrow`, `panel_label`, `icon`, `image_panel`, `inset_mm`, `mini_trend` |
| `evifig.qa` | `run_qa` (최소 글자 크기, 잘림, 높이, SVG 글자 편집 가능 여부, PDF), `audit_final_size`, `require_final_size` |
| `evifig.journal` | `load_profile("nature" \| "nature_medicine" \| "jama" \| "nejm" \| "generic_biomedical")` |
| `evifig.styles` | `apply_style`, `mm_to_inch`, `SEMANTIC_COLORS` |
| `evifig.export` | `export_figure(fig, stem)`: PDF, SVG, PNG 저장 |
| `evifig.assets` | `IconLibrary` (라이선스를 확인하는 아이콘 목록), `rasterize_svg` |
| `evifig.paper` | `run_paper_pipeline`: `evifig paper`의 Python 버전 |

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
evifig plan  examples/demo/figure.yaml   # 검증하고 계약서를 출력
evifig qa    examples/demo/figure.yaml   # 렌더링하고 QA 보고서를 출력
evifig build examples/demo/figure.yaml   # 렌더링, QA, 출처 기록 저장까지
```

`build`는 `examples/demo/output/` 아래에 `fig_demo.pdf`, `.svg`, `.png`, `fig_demo_qa.json`,
`fig_demo_provenance.json`을 씁니다. 새 계약서는 틀에서 시작할 수 있습니다.

```bash
evifig new fig2 --journal jama --type rct    # fig2.yaml 생성
```

주장 문장, 연구 유형, 대상 저널, 패널의 `role`이나 `plot` 중 하나라도 빠지면 검증에서 실패합니다.
`prohibited_encodings`에는 `truncated_y_axis`, `3d`, `rainbow_colormap`, `barplot_for_continuous_raw_data`,
`red_green_only`를 쓸 수 있습니다.

패널의 `plot`에는 `forest`, `distribution`, `longitudinal`, `roc`, `heatmap` 말고도 아래 종류를 쓸 수
있습니다. `columns`는 역할마다 패널의 `source` 표에서 어느 열을 쓸지 정하며, 대괄호 안의 역할은 생략해도
됩니다. `xlabel`과 `ylabel`은 모든 패널에서 쓸 수 있습니다.

| `plot` | `columns` | 그 밖의 키 |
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
| `rob_summary` | judgements (열 이름 목록), [weight] | `tool`, `overall`, `domains` |
| `network` | a, b, [k] | `edge_labels` |

신호등 그림, swimmer plot, 흐름도 두 가지는 중첩된 입력을 받으므로 계약서가 아니라 Python에서
호출합니다.

## 저널 프로필

| 프로필 | 1단 / 2단 폭 (mm) | 최대 높이 (mm) | 글자 크기 | 출처 상태 |
| --- | --- | --- | --- | --- |
| `nature` | 89 / 183 | 170 | 5~7 pt | 공식 페이지, 2026-09-19 확인 |
| `nature_medicine` | `nature`를 따름, 그림과 표 최대 6개 | 170 | 5~7 pt | 공식 페이지, 2026-09-19 확인 |
| `jama` | 88 / 178 | 180 | 7 pt 이상 | 공식 페이지 2026-09-19 확인, 치수는 내부 기본값 |
| `nejm` | 89 / 178 | 180 | 7 pt 이상 | 일부만 공식 확인(2026-09-19), 치수는 내부 기본값 |
| `generic_biomedical` | 90 / 180 | 180 | 5 pt 이상 | 내부 기본값 |

[`evifig/journal/`](evifig/journal)의 YAML 파일마다 근거로 삼은 공식 URL과 확인한 날짜가 적혀
있습니다. 공식 페이지에 제작용 치수가 없으면 프로필에 그렇게 밝히고, 숫자는 저널 요구 사항이 아니라
보수적으로 잡은 기본값으로 표시합니다. 최종 투고 전에는 저널의 현재 투고 규정을 다시 확인하세요.

## 신뢰 모델

자동으로 계획한 그림에는 모두 `review_required`가 붙습니다.

EviFig는 빠진 데이터를 만들어 내지 않고, 알리지 않은 채 분석을 다시 계산하지 않으며, 찾아낸 결과가
모두 본문에 들어가야 한다고 가정하지도 않습니다. 추정치와 본문에 적힌 신뢰구간 한계가 원본 표의 한
행과 허용 오차 안에서 맞을 때만 `MATCHED`로 표시합니다. 원고 본문만으로 만든 그림은 검토용 후보로
표시합니다.

설계를 결정할 때마다 적용하는 우선순위는 다음과 같습니다.

**truth > statistical correctness > reproducibility > interpretability > visual hierarchy > journal compliance > aesthetics**

(사실, 통계적 정확성, 재현성, 해석 가능성, 시각적 위계, 저널 규정 준수, 미적 완성도의 순서입니다.)

## 코딩 에이전트와 함께 쓰기

저장소에는 코딩 에이전트용 지침이 들어 있습니다. [`AGENTS.md`](AGENTS.md)와 [`CLAUDE.md`](CLAUDE.md)에
규칙 열 개가 있고(계약서 없이 그리지 않는다, 숫자를 지어내지 않는다, 렌더링과 QA를 마치기 전에는 끝났다고
하지 않는다 등), [`skills/evifig/`](skills/evifig)는 역할 프롬프트 네 개(그림 설계자, 깐깐한 통계
심사자, 그래픽 편집자, 수정 담당)를 담은 에이전트 스킬입니다. `AGENTS.md`를 읽는 에이전트는 이 저장소에서
일할 때 규칙을 자동으로 따릅니다. 다른 프로젝트에서 Claude Code로 쓰려면 스킬을 복사하세요.

```bash
cp -r skills/evifig ~/.claude/skills/
```

이런 식으로 요청하면 잘 통합니다.

| 목적 | 프롬프트 |
| --- | --- |
| 논문 첫 점검 | `manuscript.docx에 Nature Medicine 기준으로 evifig paper를 돌리고, consistency_report.json에서 NOT_FOUND인 추정치를 하나씩 설명해 줘. 숫자는 고치지 마.` |
| 그리기 전에 설계 | `skills/evifig/prompts/architect.md를 따라 Figure 2(주요 결과 forest plot과 Kaplan–Meier 곡선)의 그림 계약서를 써 줘. 그리는 코드는 아직 쓰지 마.` |
| 통계 검토 | `skills/evifig/prompts/scientific-qa.md의 통계 심사자 역할로 output/paper-demo/fig_auto_01을 검토하고, CRITICAL, MAJOR, MINOR로 나눠 적어 줘.` |
| 과제 신청서 서식 | `신청서 서식이 그림을 157 mm 폭으로 넣어. fig1.py에 placed_width_mm=157로 audit_final_size를 돌리고, 데이터는 건드리지 말고 FAIL을 모두 고쳐 줘.` |
| 자동 빌드 관문 | `evifig paper를 --strict로 돌리는 CI 단계를 추가해서, 추정치를 잘못 옮겨 적으면 빌드가 실패하게 해 줘.` |

## 개발

```bash
pytest -q                                  # 단위 테스트와 갤러리 스크립트 전체
python examples/gallery/make_images.py     # docs/images의 그림 다시 만들기
```

`tests/test_examples.py`가 갤러리 스크립트와 따라 해 보기 예제를 모두 실행하므로, 이 문서의 코드는 push할
때마다 테스트됩니다.

## 인용

논문이나 과제 신청서의 그림을 만드는 데 EviFig가 도움이 되었다면 인용해 주세요. GitHub의
"Cite this repository" 버튼은 [`CITATION.cff`](CITATION.cff)를 읽습니다.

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

## 라이선스

Apache License 2.0입니다. [`LICENSE`](LICENSE)와 [`NOTICE`](NOTICE)를 보세요.

## 감사의 글

그리기 전에 그림 계약서를 먼저 쓰는 규칙, 그리고 최종 인쇄 크기에서 글자 크기와 겹침을 확인하는 습관은
[nature-skills](https://github.com/Yuan1z0825/nature-skills)(Apache-2.0)에서 영향을 받았습니다. EviFig에는
그 프로젝트의 코드가 들어 있지 않습니다.
