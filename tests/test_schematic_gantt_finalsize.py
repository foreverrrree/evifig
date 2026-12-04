import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pytest  # noqa: E402

from pubfigure.plots.schematic import mm_canvas, box, arrow, panel_label, inset_mm, mini_trend, icon  # noqa: E402
from pubfigure.plots.gantt import gantt_plot, text_on, validate_tasks  # noqa: E402
from pubfigure.qa.final_size import audit_final_size, require_final_size  # noqa: E402


def test_canvas_units_are_millimetres():
    fig, ax = mm_canvas(120, 40)
    assert ax.get_xlim() == (0, 120) and ax.get_ylim() == (0, 40)
    assert abs(fig.get_figwidth() * 25.4 - 120) < 1e-9
    plt.close(fig)


def test_scaled_glyph_floor_fails_when_placed_narrower():
    fig, ax = mm_canvas(180, 30)
    ax.text(10, 10, "label", fontsize=5.5)
    ok = audit_final_size(fig, placed_width_mm=180)
    shrunk = audit_final_size(fig, placed_width_mm=156.6)
    assert ok["status"] == "PASS"
    assert shrunk["status"] == "FAIL"
    assert shrunk["findings"][0]["check"] == "glyph_floor"
    assert shrunk["min_effective_pt"] == pytest.approx(5.5 * 156.6 / 180, abs=0.01)
    plt.close(fig)


def test_text_outside_box_is_caught():
    fig, ax = mm_canvas(80, 30)
    box(ax, 5, 5, 8, 5, "a very long label that cannot fit", size=6)
    rep = audit_final_size(fig)
    assert any(f["check"] == "outside_box" for f in rep["findings"])
    plt.close(fig)


def test_text_inside_box_passes():
    fig, ax = mm_canvas(80, 30)
    box(ax, 5, 5, 40, 8, "fits", size=6)
    arrow(ax, (46, 9), (60, 9))
    panel_label(ax, 1, 29, "A", "title")
    rep = require_final_size(fig)
    assert rep["status"] in ("PASS", "WARN")
    plt.close(fig)


def test_overlapping_text_fails():
    fig, ax = mm_canvas(60, 20)
    ax.text(10, 10, "overlap one", fontsize=7)
    ax.text(11, 10, "overlap two", fontsize=7)
    rep = audit_final_size(fig)
    assert any(f["check"] == "text_overlap" for f in rep["findings"])
    with pytest.raises(AssertionError):
        require_final_size(fig)
    plt.close(fig)


def test_clipped_text_fails():
    fig, ax = mm_canvas(40, 20)
    ax.text(38, 10, "runs off the edge", fontsize=7)
    rep = audit_final_size(fig)
    assert any(f["check"] == "clipped" for f in rep["findings"])
    plt.close(fig)


def test_undrawn_tick_labels_are_not_audited():
    # The locator keeps ticks at 40 and 1.2 beyond these limits; matplotlib never draws them.
    fig, ax = plt.subplots(figsize=(89 / 25.4, 60 / 25.4))
    ax.step([0, 10, 36], [1.0, 0.6, 0.4], where="post")
    ax.set_xlim(-1.8, 37.7)
    ax.set_ylim(0, 1.02)
    fig.tight_layout()
    rep = audit_final_size(fig)
    assert not any(f["check"] in ("clipped", "text_overlap") for f in rep["findings"]), rep["findings"]
    texts = [f["text"] for f in audit_final_size(fig, placed_width_mm=40)["findings"]]
    assert "40" not in texts and "1.2" not in texts
    plt.close(fig)


def test_inset_and_mini_trend():
    fig, ax = mm_canvas(100, 40)
    sub = inset_mm(fig, ax, 10, 8, 50, 25)
    mini_trend(sub, [0, 1, 2], [{"y": [1, 3, 2], "color": "#D55E00", "label": "colour",
                                "label_xy": (2.05, 2)}], xticklabels=["a", "b", "c"], baseline=0.5)
    pos = sub.get_position()
    assert pos.x0 == pytest.approx(0.10) and pos.width == pytest.approx(0.50)
    assert audit_final_size(fig)["status"] in ("PASS", "WARN")
    plt.close(fig)


def test_icon_keeps_aspect():
    fig, ax = mm_canvas(50, 20)
    img = np.ones((40, 20, 4))
    _, w = icon(ax, img, 25, 10, 8)
    assert w == pytest.approx(4.0)
    plt.close(fig)


def test_gantt_rejects_out_of_range_task():
    with pytest.raises(ValueError):
        validate_tasks([{"name": "x", "start": 3, "end": 12}], 10)


def test_gantt_draws_rows_and_milestones():
    fig, ax = plt.subplots(figsize=(6, 2))
    tasks = [{"name": "one", "start": 0, "end": 2, "color": "#0072B2", "text": "20"},
             {"name": "two", "start": 2, "end": 6, "color": "#E6E6E6"}]
    gantt_plot(ax, tasks, n_periods=6, groups=["Y1", "Y2", "Y3"], milestones=[(4, "check")])
    labels = [t.get_text() for t in ax.get_yticklabels()]
    assert labels == ["two", "one"]
    assert ax.get_xlim() == (0, 6)
    plt.close(fig)


def test_text_on_contrast():
    assert text_on("#0072B2") == "white"
    assert text_on("#F0E442") != "white"


def test_icon_over_text_fails():
    fig, ax = mm_canvas(60, 20)
    ax.text(20, 10, "label under icon", fontsize=6, va="center")
    icon(ax, np.ones((40, 40, 4)), 24, 10, 4)
    rep = audit_final_size(fig)
    assert any(f["check"] == "icon_overlap" for f in rep["findings"])
    plt.close(fig)


def test_icon_clear_of_text_passes():
    fig, ax = mm_canvas(60, 20)
    ax.text(5, 10, "label", fontsize=6, va="center")
    icon(ax, np.ones((40, 40, 4)), 40, 10, 4)
    assert not any(f["check"] == "icon_overlap" for f in audit_final_size(fig)["findings"])
    plt.close(fig)


def test_gantt_lines_stay_out_of_body():
    fig, ax = plt.subplots(figsize=(6, 2))
    tasks = [{"name": "one", "start": 0, "end": 3, "color": "#0072B2", "text": "20"},
             {"name": "two", "start": 1, "end": 4, "color": "#E6E6E6"}]
    gantt_plot(ax, tasks, n_periods=4, groups=["Y1", "Y2"], milestones=[(3, "check")])
    top = len(tasks) - 0.5
    for ln in ax.get_lines():
        ys = ln.get_ydata()
        if len(ys) == 2:
            assert min(ys) >= top - 0.2
    plt.close(fig)
