"""Rebuild the README images in docs/images from the gallery scripts.

Run from the repository root:

    python examples/gallery/make_images.py

Each script still writes its own PDF, SVG and PNG under output/gallery/. The README
copies are saved at 200 dpi to keep the repository small.
"""
from pathlib import Path
import runpy
import shutil

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from pubfigure.paper import run_paper_pipeline  # noqa: E402

HERE = Path(__file__).resolve().parent
DOCS = HERE.parents[1] / "docs" / "images"
SCRIPTS = ["overview", "forest_table", "kaplan_meier", "roc", "longitudinal", "distribution",
           "heatmap", "multipanel", "schematic", "gantt"]


def main():
    DOCS.mkdir(parents=True, exist_ok=True)
    for name in SCRIPTS:
        ns = runpy.run_path(str(HERE / f"{name}.py"), run_name="__main__")
        ns["fig"].savefig(DOCS / f"{name}.png", dpi=200, bbox_inches="tight")
        plt.close("all")
        print("docs/images/" + name + ".png")

    run_paper_pipeline(HERE.parent / "paper" / "manuscript.md", journal="nature",
                       output="output/paper-demo")
    shutil.copy("output/paper-demo/fig_auto_01/fig_auto_01.png", DOCS / "paper_fig_auto_01.png")
    print("docs/images/paper_fig_auto_01.png")


if __name__ == "__main__":
    main()
