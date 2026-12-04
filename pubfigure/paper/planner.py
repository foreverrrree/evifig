from pathlib import Path
import re
import yaml

def _slug(text):
    s = re.sub(r"[^a-zA-Z0-9]+", "_", text).strip("_").lower()
    return s[:60] or "figure"

def infer_measure_from_columns(columns):
    lower = {str(c).lower() for c in columns}
    for m in ("rr","or","hr","smd","md"):
        if m in lower:
            return m.upper()
    return None

def make_contract(candidate, index, journal, study_type, output_dir):
    src = Path(candidate["path"])
    plot = candidate["plot"]
    mapping = candidate["mapping"]
    fig_id = f"fig_auto_{index:02d}"
    measure = infer_measure_from_columns(candidate.get("columns", []))
    ratio = measure in {"RR","OR","HR"} if measure else True

    panel = {
        "role": "auto_detected_result",
        "plot": plot,
        "source": str(src.resolve()),
        "columns": mapping,
        "semantic_color": "intervention",
        "auto_detected": True,
        "detection_confidence": candidate.get("confidence", 0),
    }
    if plot == "forest":
        panel.update({"null": 1.0 if ratio else 0.0, "ratio": ratio, "publication_table": True})
        panel["xlabel"] = f"{measure} (95% CI)" if measure else "Effect estimate (95% CI)"

    return {
        "figure_id": fig_id,
        "title": src.stem.replace("_", " ").strip().title(),
        "scientific_claim": {"primary": {"statement":
            f"Auto-detected result display from {src.name}; scientific interpretation requires manuscript review."}},
        "study_design": {"type": study_type},
        "panels": {"a": panel},
        "journal": {"target": journal},
        "size": {"width": "single", "height_mm": 80},
        "review_status": "review_required",
        "prohibited_encodings": ["3d", "rainbow_colormap", "red_green_only"],
        "output": {"stem": str((Path(output_dir)/fig_id/fig_id).resolve())},
    }

def write_candidate_contracts(candidates, journal, study_type, output_dir):
    output_dir = Path(output_dir); contracts=[]; idx=1
    renderable={"forest","distribution","longitudinal","survival","roc","heatmap"}
    for c in candidates:
        if c.get("plot") not in renderable or c.get("confidence",0)<0.80:
            continue
        contract=make_contract(c,idx,journal,study_type,output_dir)
        d=output_dir/contract["figure_id"]; d.mkdir(parents=True,exist_ok=True)
        path=d/"figure.yaml"
        path.write_text(yaml.safe_dump(contract,sort_keys=False,allow_unicode=True),encoding="utf-8")
        contracts.append(str(path)); idx+=1
    return contracts

def write_claim_contracts(claims, journal, study_type, output_dir, start_index=1):
    import csv
    from collections import defaultdict
    out=Path(output_dir); groups=defaultdict(list)
    for c in claims:
        if c.get("lower") is not None and c.get("upper") is not None:
            groups[c["measure"]].append(c)
    paths=[]; idx=start_index
    for measure,rows in groups.items():
        ratio=measure in {"RR","OR","HR"}
        data_dir=out/"_derived"; data_dir.mkdir(parents=True,exist_ok=True)
        csv_path=data_dir/f"claims_{measure.lower()}.csv"
        with csv_path.open("w",newline="",encoding="utf-8") as f:
            w=csv.DictWriter(f,fieldnames=["label","estimate","lower","upper","claim_id"]); w.writeheader()
            for r in rows:
                label=r.get("context","")
                if len(label)>72: label=label[:69]+"..."
                w.writerow({"label":label,"estimate":r["estimate"],"lower":r["lower"],
                            "upper":r["upper"],"claim_id":r["claim_id"]})
        fig_id=f"fig_auto_{idx:02d}"
        contract={
          "figure_id":fig_id,
          "title":f"Manuscript-reported {measure} estimates",
          "scientific_claim":{"primary":{"statement":
            "Automatically assembled from explicit effect estimates reported in the manuscript; grouping and interpretation require review."}},
          "study_design":{"type":study_type},
          "panels":{"a":{
            "role":"manuscript_reported_effects","plot":"forest","source":str(csv_path.resolve()),
            "columns":{"label":"label","estimate":"estimate","lower":"lower","upper":"upper"},
            "null":1.0 if ratio else 0.0,"ratio":ratio,"publication_table":True,
            "xlabel":f"{measure} (95% CI)","semantic_color":"intervention","auto_detected":True,
            "source_kind":"manuscript_numeric_claims","detection_confidence":0.75}},
          "journal":{"target":journal},
          "size":{"width":"single","height_mm":max(65,12*len(rows)+30)},
          "review_status":"review_required",
          "prohibited_encodings":["3d","rainbow_colormap","red_green_only"],
          "output":{"stem":str((out/fig_id/fig_id).resolve())},
        }
        d=out/fig_id; d.mkdir(parents=True,exist_ok=True)
        path=d/"figure.yaml"; path.write_text(yaml.safe_dump(contract,sort_keys=False,allow_unicode=True),encoding="utf-8")
        paths.append(str(path)); idx+=1
    return paths
