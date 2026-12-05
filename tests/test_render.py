from pathlib import Path
import matplotlib
matplotlib.use("Agg")
from evifig.contract import load_contract
from evifig.render import render_contract

def test_demo_render(tmp_path):
    src = Path(__file__).parents[1] / "examples" / "demo"
    contract = load_contract(src / "figure.yaml")
    contract["output"]["stem"] = str(tmp_path / "demo")
    fig, profile, outputs = render_contract(contract, src)
    assert Path(outputs["pdf"]).exists()
    assert Path(outputs["svg"]).exists()


def test_new_plot_types_render_from_a_contract(tmp_path):
    import numpy as np
    import pandas as pd
    import pytest

    rng = np.random.default_rng(2)
    pd.DataFrame({"device_a": rng.normal(120, 10, 40), "device_b": rng.normal(119, 10, 40)}
                 ).to_csv(tmp_path / "agreement.csv", index=False)
    pd.DataFrame({"rr": [1.2, 1.4, 0.9, 1.1, 1.6], "se": [0.1, 0.25, 0.3, 0.12, 0.4]}
                 ).to_csv(tmp_path / "trials.csv", index=False)
    contract = {
        "figure_id": "fig_new", "journal": {"target": "nature"},
        "size": {"width": "double", "height_mm": 70},
        "panels": {
            "a": {"plot": "bland_altman", "source": "agreement.csv",
                  "columns": {"a": "device_a", "b": "device_b"}},
            "b": {"plot": "funnel", "source": "trials.csv", "contours": True,
                  "columns": {"estimate": "rr", "se": "se"}, "xlabel": "Risk ratio"},
        },
        "output": {"stem": str(tmp_path / "fig_new")},
    }
    fig, profile, outputs = render_contract(contract, tmp_path)
    assert Path(outputs["pdf"]).exists()
    contract["panels"]["a"]["plot"] = "pie"
    with pytest.raises(ValueError, match="Unsupported plot type: pie; use one of"):
        render_contract(contract, tmp_path)
