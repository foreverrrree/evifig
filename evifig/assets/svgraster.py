"""Rasterise an SVG file with the system librsvg and cairo.

No Python package is needed: the two C libraries are loaded through ctypes. They ship
with most Linux desktops and with Homebrew on macOS. The PNG is cached beside a hash of
the SVG bytes and the requested height, so a rebuild reuses it.
"""
import ctypes
import ctypes.util
import hashlib
from pathlib import Path


class SvgRasterError(RuntimeError):
    pass


class _RsvgRectangle(ctypes.Structure):
    _fields_ = [("x", ctypes.c_double), ("y", ctypes.c_double),
                ("width", ctypes.c_double), ("height", ctypes.c_double)]


class _RsvgDimensionData(ctypes.Structure):
    _fields_ = [("width", ctypes.c_int), ("height", ctypes.c_int),
                ("em", ctypes.c_double), ("ex", ctypes.c_double)]


_LIBS = None


def _open(candidates):
    for name in candidates:
        if not name:
            continue
        try:
            return ctypes.CDLL(name)
        except OSError:
            continue
    return None


def _libraries():
    global _LIBS
    if _LIBS is not None:
        return _LIBS
    rsvg = _open(["librsvg-2.so.2", "librsvg-2.2.dylib", ctypes.util.find_library("rsvg-2")])
    cairo = _open(["libcairo.so.2", "libcairo.2.dylib", ctypes.util.find_library("cairo")])
    gobject = _open(["libgobject-2.0.so.0", "libgobject-2.0.0.dylib", ctypes.util.find_library("gobject-2.0")])
    if not (rsvg and cairo and gobject):
        raise SvgRasterError("librsvg, cairo and gobject are required to rasterise SVG icons")
    vp = ctypes.c_void_p
    rsvg.rsvg_handle_new_from_data.restype = vp
    rsvg.rsvg_handle_new_from_data.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.POINTER(vp)]
    rsvg.rsvg_handle_get_dimensions.restype = None
    rsvg.rsvg_handle_get_dimensions.argtypes = [vp, ctypes.POINTER(_RsvgDimensionData)]
    rsvg.rsvg_handle_render_document.restype = ctypes.c_int
    rsvg.rsvg_handle_render_document.argtypes = [vp, vp, ctypes.POINTER(_RsvgRectangle), ctypes.POINTER(vp)]
    cairo.cairo_image_surface_create.restype = vp
    cairo.cairo_image_surface_create.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int]
    cairo.cairo_create.restype = vp
    cairo.cairo_create.argtypes = [vp]
    cairo.cairo_surface_write_to_png.restype = ctypes.c_int
    cairo.cairo_surface_write_to_png.argtypes = [vp, ctypes.c_char_p]
    cairo.cairo_destroy.argtypes = [vp]
    cairo.cairo_surface_destroy.argtypes = [vp]
    gobject.g_object_unref.argtypes = [vp]
    _LIBS = (rsvg, cairo, gobject)
    return _LIBS


def rasterize_svg(svg_path, height_px=600, cache_dir=None):
    """Return the path of a PNG rendering of ``svg_path`` that is ``height_px`` tall."""
    svg_path = Path(svg_path)
    data = svg_path.read_bytes()
    key = hashlib.sha1(data + str(int(height_px)).encode()).hexdigest()[:12]
    cache = Path(cache_dir) if cache_dir else svg_path.parent / ".raster"
    cache.mkdir(parents=True, exist_ok=True)
    out = cache / f"{svg_path.stem}.{int(height_px)}.{key}.png"
    if out.exists():
        return out

    rsvg, cairo, gobject = _libraries()
    err = ctypes.c_void_p()
    handle = rsvg.rsvg_handle_new_from_data(data, len(data), ctypes.byref(err))
    if not handle:
        raise SvgRasterError(f"librsvg could not parse {svg_path.name}")
    try:
        dim = _RsvgDimensionData()
        rsvg.rsvg_handle_get_dimensions(handle, ctypes.byref(dim))
        w0 = dim.width or 100
        h0 = dim.height or 100
        height = int(height_px)
        width = max(1, round(w0 * height / h0))
        surface = cairo.cairo_image_surface_create(0, width, height)  # CAIRO_FORMAT_ARGB32
        cr = cairo.cairo_create(surface)
        try:
            viewport = _RsvgRectangle(0.0, 0.0, float(width), float(height))
            ok = rsvg.rsvg_handle_render_document(handle, cr, ctypes.byref(viewport), ctypes.byref(err))
            if not ok:
                raise SvgRasterError(f"librsvg could not render {svg_path.name}")
            if cairo.cairo_surface_write_to_png(surface, str(out).encode()) != 0:
                raise SvgRasterError(f"cairo could not write {out.name}")
        finally:
            cairo.cairo_destroy(cr)
            cairo.cairo_surface_destroy(surface)
    finally:
        gobject.g_object_unref(handle)
    return out
