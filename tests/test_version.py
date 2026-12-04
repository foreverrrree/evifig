import re
from pathlib import Path

import pubfigure


def test_version_matches_pyproject():
    # source_manifest.json records pubfigure.__version__, so it must follow the package version
    text = (Path(__file__).resolve().parents[1] / "pyproject.toml").read_text(encoding="utf-8")
    assert pubfigure.__version__ == re.search(r'^version = "([^"]+)"', text, re.M).group(1)
