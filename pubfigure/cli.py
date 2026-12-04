from pathlib import Path
import argparse
import importlib.util
import json
import platform
import yaml
import matplotlib.pyplot as plt

from .contract import load_contract, validate_contract
from .render import render_contract
from .qa import run_qa
from .paper import run_paper_pipeline

def _load_valid(path):
    c=load_contract(path)
    errors=validate_contract(c)
    if errors:
        raise SystemExit("Contract validation failed:\n- "+"\n- ".join(errors))
    return c

def cmd_new(args):
    out=Path(args.name+".yaml")
    contract={
      "figure_id":args.name,
      "title":"Replace with figure title",
      "scientific_claim":{"primary":{"statement":"Replace with primary scientific claim"}},
      "study_design":{"type":args.type},
      "panels":{"a":{"role":"primary_effect","plot":"forest","source":"results.csv",
                     "columns":{"label":"label","estimate":"estimate","lower":"lower","upper":"upper"}}},
      "journal":{"target":args.journal},
      "size":{"width":"double","height_mm":80},
      "prohibited_encodings":["3d","rainbow_colormap","red_green_only"],
      "output":{"stem":f"output/{args.name}"}
    }
    out.write_text(yaml.safe_dump(contract,sort_keys=False),encoding="utf-8")
    print(out)

def cmd_plan(args):
    print(yaml.safe_dump(_load_valid(args.contract),sort_keys=False))

def cmd_render(args):
    p=Path(args.contract)
    fig,profile,outputs=render_contract(_load_valid(p),p.parent)
    print(json.dumps(outputs,indent=2))
    plt.close(fig)

def cmd_qa(args):
    p=Path(args.contract)
    fig,profile,outputs=render_contract(_load_valid(p),p.parent)
    report=run_qa(fig=fig,profile=profile,svg_path=outputs.get("svg"),pdf_path=outputs.get("pdf"))
    print(json.dumps(report,indent=2))
    plt.close(fig)

def cmd_build(args):
    p=Path(args.contract); c=_load_valid(p)
    fig,profile,outputs=render_contract(c,p.parent)
    report=run_qa(fig=fig,profile=profile,svg_path=outputs.get("svg"),pdf_path=outputs.get("pdf"))
    stem=Path(outputs["pdf"]).with_suffix("")
    qa_path=stem.parent/(stem.name+"_qa.json")
    qa_path.write_text(json.dumps(report,indent=2),encoding="utf-8")
    provenance={"figure_id":c["figure_id"],"journal":c["journal"]["target"],
                "contract":str(p),"outputs":outputs,"qa_report":str(qa_path)}
    (stem.parent/(stem.name+"_provenance.json")).write_text(json.dumps(provenance,indent=2),encoding="utf-8")
    print(json.dumps(provenance,indent=2))
    plt.close(fig)

def cmd_paper(args):
    summary=run_paper_pipeline(
        manuscript=args.manuscript,
        results=args.results,
        journal=args.journal,
        output=args.output,
        render=not args.no_render,
    )
    print(json.dumps(summary,indent=2,ensure_ascii=False))
    if args.strict:
        qa_failed=any(
            b.get("status")!="rendered" or
            (Path(b.get("qa","")).exists() and json.loads(Path(b["qa"]).read_text()).get("overall_status")!="PASS")
            for b in summary.get("builds",[])
        )
        consistency=summary.get("consistency",{})
        unresolved=consistency.get("not_found",0)+consistency.get("ambiguous",0)
        if qa_failed or unresolved:
            raise SystemExit(2)

def cmd_doctor(args):
    checks={}
    for name in ["matplotlib","numpy","pandas","yaml","docx","pypdf","openpyxl"]:
        checks[name]="PASS" if importlib.util.find_spec(name) else "MISSING"
    checks["python"]=platform.python_version()
    checks["overall"]="PASS" if all(v!="MISSING" for k,v in checks.items() if k!="python") else "FAIL"
    print(json.dumps(checks,indent=2))

def main():
    ap=argparse.ArgumentParser(prog="pubfigure",description="Compile publication figures from an existing biomedical manuscript.")
    sub=ap.add_subparsers(required=True)

    p=sub.add_parser("paper",help="One-command manuscript-to-figures workflow")
    p.add_argument("manuscript")
    p.add_argument("--results",nargs="+",help="Optional files/directories; otherwise auto-discover beside manuscript")
    p.add_argument("--journal",default="generic_biomedical")
    p.add_argument("--output",default="pubfigure-paper")
    p.add_argument("--no-render",action="store_true")
    p.add_argument("--strict",action="store_true",help="Exit non-zero when QA fails or manuscript claims are unresolved")
    p.set_defaults(func=cmd_paper)

    p=sub.add_parser("doctor",help="Check runtime dependencies")
    p.set_defaults(func=cmd_doctor)

    p=sub.add_parser("new",help="Create an advanced manual figure contract")
    p.add_argument("name")
    p.add_argument("--journal",default="generic_biomedical")
    p.add_argument("--type",default="rct")
    p.set_defaults(func=cmd_new)

    for name,fn in [("plan",cmd_plan),("render",cmd_render),("qa",cmd_qa),("build",cmd_build)]:
        p=sub.add_parser(name); p.add_argument("contract"); p.set_defaults(func=fn)
    args=ap.parse_args(); args.func(args)

if __name__=="__main__":
    main()
