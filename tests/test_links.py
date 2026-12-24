"""Every cited source still answers. Opt-in: `uv run pytest -m network`."""

import json
import logging
import urllib.error
import urllib.request

import pytest
from conftest import PAGE, Page

log = logging.getLogger(__name__)

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/605.1.15 (KHTML, like Gecko)"


def source_urls() -> list[str]:
    page = Page()
    page.feed(PAGE.read_text(encoding="utf-8"))
    (block,) = page.find("script", type="application/json", id="data")
    return [row[2] for row in json.loads(block.text)["sources"]]


def test_sources_present() -> None:
    urls = source_urls()
    assert urls and all(u.startswith("https://") for u in urls)
    assert len(urls) == len(set(urls)), "duplicate source URL"


@pytest.mark.network
@pytest.mark.parametrize("url", source_urls())
def test_source_resolves(url: str) -> None:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            log.info("%s -> %s %s", url, r.status, r.url)
            assert r.status < 400
    except urllib.error.HTTPError as e:
        # A Cloudflare bot challenge says nothing about whether the page exists.
        if e.code == 403 and (e.headers.get("server") or "").lower() == "cloudflare":
            pytest.skip(f"{url} -> 403 Cloudflare bot challenge; check by hand")
        pytest.fail(f"{url} -> HTTP {e.code}")
