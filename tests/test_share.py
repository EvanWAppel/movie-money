"""Link previews and icons: what a pasted URL looks like in Slack, iMessage or LinkedIn."""

import struct

import pytest
from conftest import PAGE, Page

SITE = PAGE.parent
BASE = "https://movie-money.evanappel.me/"


def png_size(name: str) -> tuple[int, int]:
    head = (SITE / name).read_bytes()[:24]
    assert head[:8] == b"\x89PNG\r\n\x1a\n", f"{name} is not a PNG"
    w, h = struct.unpack(">II", head[16:24])
    return w, h


def meta(page: Page, **attr: str) -> str:
    (m,) = page.find("meta", **attr)
    return m.attrs.get("content") or ""


def test_description(page: Page) -> None:
    assert len(meta(page, name="description")) > 50


@pytest.mark.parametrize("prop", ["og:title", "og:description", "og:url", "og:image", "og:image:alt"])
def test_open_graph(page: Page, prop: str) -> None:
    assert meta(page, property=prop)


def test_og_image_is_absolute_and_present(page: Page) -> None:
    url = meta(page, property="og:image")
    assert url.startswith(BASE), "crawlers need an absolute URL"
    assert png_size(url.removeprefix(BASE)) == (1200, 630)
    assert meta(page, property="og:image:width") == "1200"
    assert meta(page, property="og:image:height") == "630"


def test_twitter_card(page: Page) -> None:
    assert meta(page, name="twitter:card") == "summary_large_image"


def test_icons_present(page: Page) -> None:
    (svg,) = page.find("link", rel="icon")
    assert (SITE / (svg.attrs["href"] or "")).read_text().lstrip().startswith("<svg")
    (apple,) = page.find("link", rel="apple-touch-icon")
    assert png_size(apple.attrs["href"] or "") == (180, 180)
