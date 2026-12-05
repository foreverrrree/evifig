from pathlib import Path

def export_figure(fig, stem, dpi=300, formats=("pdf","svg","png")):
    stem = Path(stem)
    stem.parent.mkdir(parents=True, exist_ok=True)
    out = {}
    for fmt in formats:
        path = stem.with_suffix("." + fmt)
        kwargs = {"bbox_inches": "tight"}
        if fmt in {"png", "tif", "tiff"}:
            kwargs["dpi"] = dpi
        fig.savefig(path, **kwargs)
        out[fmt] = str(path)
    return out
