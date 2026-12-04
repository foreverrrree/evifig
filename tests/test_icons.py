import pytest

from pubfigure.assets import IconLibrary, IconLicenseError, SvgRasterError, rasterize_svg

SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="20" height="40" viewBox="0 0 20 40">
<rect x="5" y="5" width="10" height="30" fill="#0072B2"/></svg>"""


def _manifest(tmp_path, license_name):
    (tmp_path / "bar.svg").write_text(SVG)
    (tmp_path / "manifest.yaml").write_text(
        "icons:\n  bar:\n    file: bar.svg\n    license: %s\n    author: test\n    source: local\n" % license_name)
    return tmp_path / "manifest.yaml"


def _raster_available(tmp_path):
    (tmp_path / "probe.svg").write_text(SVG)
    try:
        rasterize_svg(tmp_path / "probe.svg", height_px=40)
        return True
    except SvgRasterError:
        return False


def test_disallowed_licence_is_refused(tmp_path):
    lib = IconLibrary(_manifest(tmp_path, "cc-by-sa-4.0"))
    with pytest.raises(IconLicenseError):
        lib.entry("bar")


def test_missing_field_is_refused(tmp_path):
    (tmp_path / "bar.svg").write_text(SVG)
    (tmp_path / "manifest.yaml").write_text("icons:\n  bar:\n    file: bar.svg\n    license: cc-0\n")
    with pytest.raises(IconLicenseError):
        IconLibrary(tmp_path / "manifest.yaml").entry("bar")


def test_raster_trim_recolor_and_provenance(tmp_path):
    if not _raster_available(tmp_path):
        pytest.skip("librsvg or cairo not installed")
    lib = IconLibrary(_manifest(tmp_path, "cc-0"))
    img = lib.image("bar", height_px=80, recolor="#D55E00")
    h, w = img.shape[:2]
    assert h == pytest.approx(60, abs=2) and w == pytest.approx(20, abs=2)
    assert img[h // 2, w // 2, 0] == pytest.approx(0xD5 / 255, abs=0.01)
    assert lib.used()[0]["license"] == "cc-0"
    assert len(lib.used(reset=True)) == 1 and lib.used() == []
