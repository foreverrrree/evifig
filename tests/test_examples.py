"""The README shows these scripts; keep them running."""
from pathlib import Path
import runpy
import shutil

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pytest  # noqa: E402

from evifig.paper import run_paper_pipeline  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
GALLERY = ["overview", "forest_table", "kaplan_meier", "roc", "longitudinal", "distribution",
           "heatmap", "multipanel", "schematic", "gantt",
           "mean_error", "paired", "violin", "histogram", "spaghetti", "grouped_bar",
           "stacked_bar", "correlation", "bland_altman", "km_risk_table", "cumulative_incidence", "waterfall",
           "swimmer", "volcano", "manhattan", "pr_curve", "calibration", "decision_curve",
           "funnel", "rob_traffic_light", "rob_summary", "network", "prisma", "consort"]


@pytest.fixture
def workdir(tmp_path, monkeypatch):
    shutil.copytree(ROOT / "examples", tmp_path / "examples")
    monkeypatch.chdir(tmp_path)
    yield tmp_path
    plt.close("all")


@pytest.mark.parametrize("name", GALLERY)
def test_gallery_script_renders_and_passes_final_size_qa(workdir, name):
    # each script calls require_final_size, which raises on failure
    runpy.run_path(f"examples/gallery/{name}.py", run_name="__main__")
    for ext in ("pdf", "svg", "png"):
        assert (workdir / "output" / "gallery" / f"{name}.{ext}").exists()


def test_final_size_example_reports_both_failures(workdir, capsys):
    runpy.run_path("examples/gallery/final_size_qa.py", run_name="__main__")
    out = capsys.readouterr().out
    assert "180 mm: FAIL" in out and "157 mm: FAIL" in out
    assert "glyph_floor | Recruitment and consent | 4.8" in out


def test_paper_example_flags_the_mistyped_limit(workdir):
    summary = run_paper_pipeline("examples/paper/manuscript.md", journal="nature",
                                 output="out")
    assert summary["study_type"] == "systematic_review"
    assert summary["consistency"] == {"matched": 2, "ambiguous": 0, "not_found": 1, "total": 3}
    assert summary["builds"][0]["status"] == "rendered"
