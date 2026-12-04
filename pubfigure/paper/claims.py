import re

EFFECT_RE = re.compile(
    r"(?P<measure>RR|OR|HR|MD|SMD|AUC)\s*[:=]?\s*"
    r"(?P<estimate>-?\d+(?:\.\d+)?)"
    r"(?:\s*[,;]?\s*(?:95\s*%\s*)?CI\s*[:=]?\s*"
    r"[\(\[]?\s*(?P<lower>-?\d+(?:\.\d+)?)\s*"
    r"(?:-|–|—|to|,)\s*(?P<upper>-?\d+(?:\.\d+)?)\s*[\)\]]?)?",
    re.I,
)
P_RE = re.compile(r"\bP\s*(?:=|<|>)\s*(0?\.\d+|1(?:\.0+)?)", re.I)

def detect_study_type(text):
    t = text.lower()
    if "network meta-analysis" in t or "network meta analysis" in t:
        return "nma"
    if "systematic review" in t or "meta-analysis" in t or "meta analysis" in t:
        return "systematic_review"
    if "randomized controlled trial" in t or "randomised controlled trial" in t or "randomized trial" in t:
        return "rct"
    if "cohort" in t:
        return "cohort"
    if "diagnostic" in t and ("roc" in t or "auc" in t):
        return "diagnostic"
    return "unspecified"

# A heading is a line holding only the word, as a plain line, a setext heading (underlined
# on the next line) or a Markdown ATX heading ("## Results", optionally closed with "##").
def _heading_re(words):
    return re.compile(rf"(?im)^\s*(?:#{{1,6}}[ \t]+)?(?:{words})(?:[ \t]+#+)?\s*$")

RESULTS_HEADING_RE = _heading_re("results?")
STOP_HEADING_RE = _heading_re("discussion|conclusions?")

def _results_slice(text):
    m = RESULTS_HEADING_RE.search(text)
    if not m:
        return text
    tail = text[m.end():]
    stop = STOP_HEADING_RE.search(tail)
    return tail[:stop.start()] if stop else tail

def extract_numeric_claims(text, context_chars=180):
    body = _results_slice(text)
    claims = []
    for i, m in enumerate(EFFECT_RE.finditer(body), start=1):
        lo = max(0, m.start() - context_chars)
        hi = min(len(body), m.end() + context_chars)
        context = " ".join(body[lo:hi].split())
        p = P_RE.search(context)
        claims.append({
            "claim_id": f"claim_{i:03d}",
            "measure": m.group("measure").upper(),
            "estimate": float(m.group("estimate")),
            "lower": float(m.group("lower")) if m.group("lower") else None,
            "upper": float(m.group("upper")) if m.group("upper") else None,
            "p_value_text": p.group(0) if p else None,
            "context": context,
        })
    return claims
