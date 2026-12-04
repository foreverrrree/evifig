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
