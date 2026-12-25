"""Every cited source still answers. Opt-in: `uv run pytest -m network`."""

import logging
import urllib.error
import urllib.request

import pytest
from conftest import PAGE, load_data, parse

log = logging.getLogger(__name__)

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/605.1.15 (KHTML, like Gecko)"

# Parametrize needs the URLs at collection time. If the data block is broken, keep the
# exception and re-raise it inside a test, so it reports as a failure, not a collection crash.
try:
    URLS: list[str | None] = [row[2] for row in load_data(parse(PAGE.read_text(encoding="utf-8")))["sources"]]
    LOAD_ERROR: Exception | None = None
except Exception as e:  # noqa: BLE001 — re-raised inside test_source_resolves
    URLS, LOAD_ERROR = [None], e


def test_sources_present(data: dict) -> None:
    urls = [row[2] for row in data["sources"]]
    assert urls and all(u.startswith("https://") for u in urls)
    assert len(urls) == len(set(urls)), "duplicate source URL"


@pytest.mark.network
@pytest.mark.parametrize("url", URLS)
def test_source_resolves(url: str | None) -> None:
    if LOAD_ERROR is not None:
        raise LOAD_ERROR
    assert url is not None
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            body = r.read(2048)
            log.info("%s -> %s %s (%d bytes)", url, r.status, r.url, len(body))
            assert r.status < 400
            if r.status == 202 or not body:
                pytest.skip(f"{url} -> {r.status} with {len(body)} bytes; likely a bot interstitial, check by hand")
    except urllib.error.HTTPError as e:
        # A Cloudflare bot challenge says nothing about whether the page exists.
        if e.code == 403 and (e.headers.get("server") or "").lower() == "cloudflare":
            pytest.skip(f"{url} -> 403 Cloudflare bot challenge; check by hand")
        pytest.fail(f"{url} -> HTTP {e.code}")
