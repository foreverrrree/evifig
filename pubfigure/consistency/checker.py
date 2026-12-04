from pathlib import Path
import math
import pandas as pd

MEASURE_COLUMNS = {
    "RR": ["rr", "risk_ratio"],
    "OR": ["or", "odds_ratio"],
    "HR": ["hr", "hazard_ratio"],
    "MD": ["md", "mean_difference"],
    "SMD": ["smd", "standardized_mean_difference", "standardised_mean_difference"],
    "AUC": ["auc"],
}
LOWER = ["lower","lcl","ci_low","ci_lower","lower_ci","lower95","ci_l"]
UPPER = ["upper","ucl","ci_high","ci_upper","upper_ci","upper95","ci_u"]

def _norm(s):
    return str(s).strip().lower().replace(" ", "_").replace("-", "_")

def _pick(cols, candidates):
    lookup={_norm(c):c for c in cols}
    for c in candidates:
        if c in lookup: return lookup[c]
    return None

def _close(a,b,atol=0.005,rtol=0.005):
    if a is None or b is None: return None
    return math.isclose(float(a),float(b),abs_tol=atol,rel_tol=rtol)

def crosscheck_claims(claims, table_records, atol=0.005, rtol=0.005):
    checks=[]
    for claim in claims:
        measure=claim.get("measure"); matches=[]
        for rec in table_records:
            path=rec.get("path")
            if rec.get("plot")!="forest" or not path: continue
            try:
                p=Path(path)
                if p.suffix.lower()==".csv": df=pd.read_csv(p)
                elif p.suffix.lower()==".tsv": df=pd.read_csv(p,sep="\t")
                elif p.suffix.lower() in {".xlsx",".xls"}: df=pd.read_excel(p)
                else: continue
            except Exception:
                continue
            cols=list(df.columns)
            est_col=_pick(cols,MEASURE_COLUMNS.get(measure,[]))
            if est_col is None:
                mapped=rec.get("mapping",{}).get("estimate")
                if mapped and _norm(mapped) in {"estimate","effect"}: est_col=mapped
            lo_col=_pick(cols,LOWER) or rec.get("mapping",{}).get("lower")
            hi_col=_pick(cols,UPPER) or rec.get("mapping",{}).get("upper")
            if not est_col or est_col not in df.columns: continue
            for idx,row in df.iterrows():
                try:
                    est_ok=_close(claim["estimate"],row[est_col],atol,rtol)
                    lo_ok=True if claim.get("lower") is None else (lo_col in df.columns and _close(claim["lower"],row[lo_col],atol,rtol))
                    hi_ok=True if claim.get("upper") is None else (hi_col in df.columns and _close(claim["upper"],row[hi_col],atol,rtol))
                except Exception:
                    continue
                if est_ok and lo_ok and hi_ok:
                    label_col=rec.get("mapping",{}).get("label")
                    matches.append({"path":str(p),"row":int(idx),
                        "label":str(row[label_col]) if label_col in df.columns else None,
                        "estimate_column":est_col,"lower_column":lo_col,"upper_column":hi_col})
        status="MATCHED" if len(matches)==1 else ("AMBIGUOUS" if len(matches)>1 else "NOT_FOUND")
        checks.append({"claim_id":claim.get("claim_id"),"measure":measure,"estimate":claim.get("estimate"),
                       "lower":claim.get("lower"),"upper":claim.get("upper"),"status":status,
                       "matches":matches,"context":claim.get("context")})
    summary={"matched":sum(c["status"]=="MATCHED" for c in checks),
             "ambiguous":sum(c["status"]=="AMBIGUOUS" for c in checks),
             "not_found":sum(c["status"]=="NOT_FOUND" for c in checks),"total":len(checks)}
    return {"summary":summary,"checks":checks}
