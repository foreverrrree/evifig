from pathlib import Path
import json
import pandas as pd

SUPPORTED = {".csv", ".tsv", ".xlsx", ".xls", ".json"}

ALIASES = {
    "label": {"label","study","studies","subgroup","outcome","variable","term","comparison"},
    "estimate": {"estimate","effect","rr","or","hr","md","smd","beta","coef","coefficient"},
    "lower": {"lower","lcl","ci_low","ci_lower","lower_ci","lower95","ci_l"},
    "upper": {"upper","ucl","ci_high","ci_upper","upper_ci","upper95","ci_u"},
    "weight": {"weight","weight_percent","weight_pct"},
    "time": {"time","visit","week","month","day","followup","follow_up"},
    "event": {"event","status","death","outcome_event"},
    "group": {"group","arm","treatment","intervention"},
    "value": {"value","score","measurement","y"},
    "truth": {"truth","y_true","actual","class","label_true"},
    "score": {"score","probability","risk","prediction","predicted"},
}

def _norm(s):
    return str(s).strip().lower().replace(" ", "_").replace("-", "_")

def _find(cols, role):
    norm = {_norm(c): c for c in cols}
    for alias in ALIASES[role]:
        if alias in norm:
            return norm[alias]
    return None

def load_table(path):
    path = Path(path)
    s = path.suffix.lower()
    if s == ".csv":
        return pd.read_csv(path)
    if s == ".tsv":
        return pd.read_csv(path, sep="\t")
    if s in {".xlsx", ".xls"}:
        return pd.read_excel(path)
    if s == ".json":
        obj = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(obj, list):
            return pd.DataFrame(obj)
        if isinstance(obj, dict):
            for v in obj.values():
                if isinstance(v, list):
                    return pd.DataFrame(v)
        raise ValueError("JSON result file must contain a record list")
    raise ValueError(f"Unsupported result format: {s}")

def classify_table(df):
    cols = list(df.columns)
    found = {role: _find(cols, role) for role in ALIASES}
    if found["estimate"] and found["lower"] and found["upper"]:
        label = found["label"] or cols[0]
        return "forest", {
            "label": label, "estimate": found["estimate"],
            "lower": found["lower"], "upper": found["upper"],
            **({"weight": found["weight"]} if found["weight"] else {})
        }, 0.98
    if found["time"] and found["event"]:
        mapping = {"time": found["time"], "event": found["event"]}
        if found["group"]:
            mapping["group"] = found["group"]
        return "survival", mapping, 0.95
    if found["truth"] and found["score"] and found["truth"] != found["score"]:
        return "roc", {"truth": found["truth"], "score": found["score"]}, 0.92
    if found["time"] and found["estimate"]:
        mapping = {"time": found["time"], "estimate": found["estimate"]}
        if found["lower"] and found["upper"]:
            mapping.update(lower=found["lower"], upper=found["upper"])
        return "longitudinal", mapping, 0.90
    if found["group"] and found["value"]:
        return "distribution", {"group": found["group"], "value": found["value"]}, 0.86
    return "unknown", {}, 0.0

def scan_results(paths):
    discovered = []
    for item in paths:
        p = Path(item)
        candidates = [p] if p.is_file() else [x for x in p.rglob("*") if x.suffix.lower() in SUPPORTED]
        for f in sorted(candidates):
            try:
                df = load_table(f)
                plot, mapping, confidence = classify_table(df)
                discovered.append({
                    "path": str(f), "rows": int(len(df)),
                    "columns": [str(x) for x in df.columns],
                    "plot": plot, "mapping": mapping, "confidence": confidence,
                })
            except Exception as e:
                discovered.append({"path": str(f), "error": str(e), "plot": "unreadable", "confidence": 0.0})
    return discovered
