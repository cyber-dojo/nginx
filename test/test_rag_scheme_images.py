import io

import requests
from PIL import Image

_NGINX_PORT = 8180
_BASE_URL = f"http://localhost:{_NGINX_PORT}"

# Every traffic-light image, served once per rag_scheme directory.
_TRAFFIC_LIGHT_NAMES = [
    "amber", "amber_special", "blank",
    "circle-checkout", "circle-cross", "circle-cross-amber",
    "circle-cross-green", "circle-cross-red", "circle-revert", "circle-tick",
    "create", "faulty", "file_code", "file_test",
    "green", "green_special",
    "marker_amber", "marker_create", "marker_faulty", "marker_file_code",
    "marker_file_test", "marker_green", "marker_pulling", "marker_red",
    "marker_timed_out", "pulling", "red", "red_special", "timed_out",
]

# Each rag_scheme's master red/amber/green, as baked into its lights.
_RAG_MASTERS = {
    "2020": {"red": (250, 17, 0), "amber": (236, 251, 8), "green": (64, 255, 0)},
    "2026": {"red": (240, 68, 34), "amber": (248, 208, 0), "green": (32, 240, 176)},
}


def _get(path):
    """Returns the 200 response nginx serves for path."""
    r = requests.get(f"{_BASE_URL}{path}", timeout=2)
    assert r.status_code == 200, f"{path}: expected 200, got {r.status_code}"
    return r


def _top_colours(path, count):
    """Returns the count most frequent opaque RGB colours of the image at path, most frequent first."""
    image = Image.open(io.BytesIO(_get(path).content)).convert("RGBA")
    counts = {}
    for r, g, b, a in image.get_flattened_data():
        if a == 255:
            counts[(r, g, b)] = counts.get((r, g, b), 0) + 1
    return sorted(counts, key=counts.get, reverse=True)[:count]


def test_e3b81d01():
    """Every rag_scheme directory serves every traffic-light image."""
    for scheme in _RAG_MASTERS:
        for name in _TRAFFIC_LIGHT_NAMES:
            _get(f"/images/traffic-light/{scheme}/{name}.png")


def test_e3b81d02():
    """Each rag_scheme's red, amber and green lights are filled with that scheme's master colour."""
    for scheme, masters in _RAG_MASTERS.items():
        for colour, rgb in masters.items():
            path = f"/images/traffic-light/{scheme}/{colour}.png"
            assert _top_colours(path, 1) == [rgb], path


def test_e3b81d03():
    """Each rag_scheme has its own favicon, and /favicon.ico serves the default 2020 one."""
    favicon_2020 = _get("/images/favicon/2020.ico").content
    favicon_2026 = _get("/images/favicon/2026.ico").content
    assert favicon_2020 != favicon_2026
    assert _get("/favicon.ico").content == favicon_2020


def test_e3b81d05():
    """A request for a fingerprinted /assets/favicon-*.ico ends at the default 2020 favicon."""
    favicon_2020 = _get("/images/favicon/2020.ico").content
    assert _get("/assets/favicon-3f9a1c.ico").content == favicon_2020


def test_e3b81d04():
    """The logos are drawn in the default 2020 red and green."""
    for path in ["/images/cyber-dojo.png", "/images/home_page_logo.png"]:
        assert _top_colours(path, 2) == [(243, 15, 15), (14, 249, 14)], path
