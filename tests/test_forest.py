import matplotlib
matplotlib.use("Agg")
import pytest
from pubfigure.plots.forest import validate_forest_data, forest_table_plot

def test_validate_forest_rejects_bad_ci():
    with pytest.raises(ValueError):
        validate_forest_data([1.2],[1.3],[1.5],ratio=True)

def test_validate_forest_rejects_nonpositive_ratio():
    with pytest.raises(ValueError):
        validate_forest_data([1.2],[0.0],[1.5],ratio=True)

def test_forest_table_layout():
    fig,axes=forest_table_plot(["Overall","Subgroup A"],[1.5,1.3],[1.2,1.0],[1.8,1.7],
                               weights=[60,40],xlabel="Risk ratio (95% CI)")
    assert set(axes)=={"labels","effect","values","weights"}
    assert axes["effect"].get_xscale()=="log"
    fig.canvas.draw()


def _xtick_labels(ax):
    ax.figure.canvas.draw()
    lo, hi = sorted(ax.get_xlim())
    return [t.get_text() for t in ax.get_xticklabels() if lo <= t.get_position()[0] <= hi]


def test_forest_plot_ratio_ticks_are_plain_numbers():
    import matplotlib.pyplot as plt
    from pubfigure.plots.forest import forest_plot
    fig, ax = plt.subplots()
    forest_plot(ax, ["Overall", "A", "B"], [1.54, 1.46, 1.72], [1.31, 1.22, 1.20], [1.82, 1.75, 2.46])
    assert _xtick_labels(ax) == ["1", "1.25", "1.5", "2", "2.5"]
    assert ax.get_xlim()[0] < 1 < ax.get_xlim()[1]
    plt.close(fig)


def test_forest_plot_wide_ratio_range_falls_back_without_mathtext():
    import matplotlib.pyplot as plt
    from pubfigure.plots.forest import forest_plot
    fig, ax = plt.subplots()
    forest_plot(ax, ["A", "B"], [0.05, 20], [0.01, 5], [0.2, 80])
    labels = _xtick_labels(ax)
    assert labels and not any("$" in s or "10^" in s for s in labels)
    plt.close(fig)


def test_forest_table_keeps_xlabel_inside_short_figures():
    import matplotlib.pyplot as plt
    from pubfigure.qa import audit_final_size
    args = (["Overall", "A", "B"], [1.54, 1.46, 1.72], [1.31, 1.22, 1.20], [1.82, 1.75, 2.46])
    short, axes = forest_table_plot(*args, xlabel="Risk ratio (95% CI)", figsize=(120 / 25.4, 40 / 25.4))
    assert not any(f["check"] == "clipped" for f in audit_final_size(short)["findings"])
    tall, tall_axes = forest_table_plot(*args, xlabel="Risk ratio (95% CI)", figsize=(120 / 25.4, 91 / 25.4))
    assert tall_axes["effect"].get_position().y0 == pytest.approx(0.18)  # unchanged when there is room
    plt.close(short); plt.close(tall)
