from pathlib import Path
import copy
import yaml

def profile_dir():
    return Path(__file__).resolve().parent

def _merge(base, override):
    out=copy.deepcopy(base)
    for k,v in override.items():
        if k=="inherits":
            continue
        if isinstance(v,dict) and isinstance(out.get(k),dict):
            out[k]=_merge(out[k],v)
        else:
            out[k]=copy.deepcopy(v)
    return out

def load_profile(name):
    aliases = {
        "nature medicine": "nature_medicine",
        "nature-medicine": "nature_medicine",
        "new england journal of medicine": "nejm",
    }
    key = aliases.get(name.strip().lower(), name.strip().lower().replace(" ", "_"))
    path = profile_dir() / f"{key}.yaml"
    if not path.exists():
        raise FileNotFoundError(f"Unknown journal profile: {name}")
    with path.open("r", encoding="utf-8") as f:
        profile=yaml.safe_load(f)
    parent=profile.get("inherits")
    if parent:
        return _merge(load_profile(parent),profile)
    return profile
