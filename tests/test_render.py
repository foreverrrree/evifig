from pathlib import Path
import matplotlib
matplotlib.use("Agg")
from pubfigure.contract import load_contract
from pubfigure.render import render_contract

def test_demo_render(tmp_path):
    src = Path(__file__).parents[1] / "examples" / "demo"
    contract = load_contract(src / "figure.yaml")
    contract["output"]["stem"] = str(tmp_path / "demo")
    fig, profile, outputs = render_contract(contract, src)
    assert Path(outputs["pdf"]).exists()
    assert Path(outputs["svg"]).exists()
