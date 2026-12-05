import re
from pathlib import Path

import evifig


def test_version_matches_pyproject():
    # source_manifest.json records evifig.__version__, so it must follow the package version
    text = (Path(__file__).resolve().parents[1] / "pyproject.toml").read_text(encoding="utf-8")
    assert evifig.__version__ == re.search(r'^version = "([^"]+)"', text, re.M).group(1)
