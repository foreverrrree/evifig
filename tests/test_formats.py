from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")

from pubfigure.paper.pipeline import discover_result_inputs
from pubfigure.paper.results import load_table
from pubfigure.render import render_contract

def test_autodiscover_conventional_subdir(tmp_path):
    manuscript=tmp_path/"paper.txt"
    manuscript.write_text("Results",encoding="utf-8")
    d=tmp_path/"analysis"; d.mkdir()
    (d/"effects.csv").write_text("study,rr,lower,upper\nA,1.2,1.0,1.4\n",encoding="utf-8")
    found=discover_result_inputs(manuscript)
    assert d/"effects.csv" in found

def test_xlsx_load_and_render(tmp_path):
    x=tmp_path/"effects.xlsx"
    pd.DataFrame({"study":["A"],"rr":[1.2],"lower":[1.0],"upper":[1.4]}).to_excel(x,index=False)
    assert list(load_table(x).columns)==["study","rr","lower","upper"]
    c={
      "figure_id":"x","title":"X","scientific_claim":{"primary":{"statement":"x"}},
      "study_design":{"type":"systematic_review"},
      "panels":{"a":{"role":"primary_effect","plot":"forest","source":str(x),
                     "columns":{"label":"study","estimate":"rr","lower":"lower","upper":"upper"},
                     "ratio":True,"publication_table":True}},
      "journal":{"target":"generic_biomedical"},
      "size":{"width":"single","height_mm":70},
      "output":{"stem":str(tmp_path/"out")}
    }
    fig,profile,outputs=render_contract(c,tmp_path)
    assert Path(outputs["pdf"]).exists()
