from pathlib import Path
import pandas as pd
from pubfigure.paper.claims import detect_study_type, extract_numeric_claims
from pubfigure.paper.results import classify_table
from pubfigure.paper.pipeline import run_paper_pipeline

def test_claim_and_study_detection():
    text = """Results
    In this systematic review and meta-analysis, response improved (RR 1.54, 95% CI 1.31–1.82; P=0.002).
    Discussion
    """
    assert detect_study_type(text) == "systematic_review"
    claims = extract_numeric_claims(text)
    assert claims[0]["measure"] == "RR"
    assert claims[0]["estimate"] == 1.54
    assert claims[0]["lower"] == 1.31

def test_result_schema_forest():
    df = pd.DataFrame({"study":["A"],"rr":[1.2],"lower":[1.0],"upper":[1.4]})
    plot, mapping, conf = classify_table(df)
    assert plot == "forest"
    assert conf > 0.9

def test_paper_pipeline_text_and_csv(tmp_path):
    manuscript = tmp_path/"paper.txt"
    manuscript.write_text("Results\nCohort analysis showed HR 0.72, 95% CI 0.58–0.90.\nDiscussion", encoding="utf-8")
    results = tmp_path/"results"
    results.mkdir()
    (results/"effect.csv").write_text("study,hr,lower,upper\nOverall,0.72,0.58,0.90\n", encoding="utf-8")
    out = tmp_path/"out"
    summary = run_paper_pipeline(manuscript, [results], output=out, render=False)
    assert summary["study_type"] == "cohort"
    assert summary["contracts_created"] == 1
    assert (out/"REPORT.md").exists()

def test_manuscript_only_fallback(tmp_path):
    manuscript = tmp_path/"paper.txt"
    manuscript.write_text(
        "Results\nMeta-analysis showed RR 1.54, 95% CI 1.31–1.82 and OR 1.20, 95% CI 1.05–1.37.\nDiscussion",
        encoding="utf-8"
    )
    out = tmp_path/"out"
    summary = run_paper_pipeline(manuscript, results=None, output=out, render=False)
    assert summary["source_mode"] == "manuscript_claims"
    assert summary["contracts_created"] == 2
