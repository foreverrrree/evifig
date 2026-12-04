"""Licensed icon library for schematic panels.

Icons come from a local manifest (YAML) that records, for every icon, the file, the
licence, the author and the source URL. Only licences on the allow list are served,
so an icon that would need attribution or share-alike terms cannot slip into a figure
by accident. ``used()`` returns the entries a figure actually drew, for its
provenance record.

Manifest format::

    icons:
      smartphone:
        file: smartphone.svg
        license: cc-0
        author: OpenClipart
        source: https://github.com/duerrsimon/bioicons/...
"""
from pathlib import Path

import numpy as np
import yaml

from .svgraster import rasterize_svg

ALLOWED_LICENSES = frozenset({"cc-0", "cc0", "mit", "public-domain"})


class IconLicenseError(ValueError):
    pass


class IconLibrary:
    def __init__(self, manifest, allowed=ALLOWED_LICENSES):
        self.manifest = Path(manifest)
        self.root = self.manifest.parent
        with self.manifest.open(encoding="utf-8") as f:
            self.entries = (yaml.safe_load(f) or {}).get("icons", {})
        self.allowed = frozenset(a.lower() for a in allowed)
        self._used = {}

    def entry(self, name):
        if name not in self.entries:
            raise KeyError(f"icon not in manifest: {name}")
        e = dict(self.entries[name])
        lic = str(e.get("license", "")).lower()
        if lic not in self.allowed:
            raise IconLicenseError(f"icon {name} has licence {lic!r}, not in {sorted(self.allowed)}")
        for field in ("file", "author", "source"):
            if not e.get(field):
                raise IconLicenseError(f"icon {name} lacks {field} in the manifest")
        path = self.root / e["file"]
        if not path.exists():
            raise FileNotFoundError(path)
        e["path"] = path
        return e

    def image(self, name, height_px=600, trim=True, recolor=None):
        """RGBA float array of the icon, trimmed to its visible pixels.

        ``recolor`` paints every visible pixel one colour (keeping alpha), which makes a
        multi-colour clip-art icon match a restrained figure palette.
        """
        import matplotlib.image as mpimg
        e = self.entry(name)
        png = rasterize_svg(e["path"], height_px=height_px)
        img = mpimg.imread(png)
        if img.ndim == 2:
            img = np.dstack([img, img, img, np.ones_like(img)])
        if img.shape[2] == 3:
            img = np.dstack([img, np.ones(img.shape[:2])])
        if trim:
            alpha = img[..., 3] > 0.02
            if alpha.any():
                rows = np.where(alpha.any(axis=1))[0]
                cols = np.where(alpha.any(axis=0))[0]
                img = img[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1]
        if recolor is not None:
            from matplotlib.colors import to_rgb
            img = img.copy()
            img[..., :3] = to_rgb(recolor)
        self._used[name] = {k: v for k, v in e.items() if k != "path"}
        return img

    def used(self, *, reset=False):
        """Provenance of the icons drawn so far; ``reset=True`` starts a new record (one per figure)."""
        out = [dict(name=k, **v) for k, v in sorted(self._used.items())]
        if reset:
            self._used = {}
        return out
