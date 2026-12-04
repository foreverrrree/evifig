REQUIRED_TOP = ("figure_id", "title", "scientific_claim", "study_design", "panels", "journal")

def validate_contract(contract):
    errors = []
    for key in REQUIRED_TOP:
        if key not in contract:
            errors.append(f"Missing top-level field: {key}")
    if not contract.get("scientific_claim", {}).get("primary", {}).get("statement"):
        errors.append("Missing scientific_claim.primary.statement")
    if not contract.get("study_design", {}).get("type"):
        errors.append("Missing study_design.type")
    panels = contract.get("panels", {})
    if not isinstance(panels, dict) or not panels:
        errors.append("panels must be a non-empty mapping")
    else:
        for label, panel in panels.items():
            if not panel.get("role"):
                errors.append(f"Panel {label}: missing role")
            if not panel.get("plot"):
                errors.append(f"Panel {label}: missing plot")
    if not contract.get("journal", {}).get("target"):
        errors.append("Missing journal.target")
    prohibited = set(contract.get("prohibited_encodings", []))
    supported = {"truncated_y_axis", "3d", "rainbow_colormap",
                 "barplot_for_continuous_raw_data", "red_green_only"}
    unknown = prohibited - supported
    if unknown:
        errors.append(f"Unknown prohibited encodings: {sorted(unknown)}")
    return errors
