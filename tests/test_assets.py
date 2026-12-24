"""The page loads nothing beyond Google Fonts and calls no network APIs."""

import re
from urllib.parse import urlparse

import pytest
from conftest import Page

ALLOWED_HOSTS = {"fonts.googleapis.com", "fonts.gstatic.com"}
# Attributes that make the browser fetch something. <a href> is a link, not a load.
LOADERS = {"script": "src", "link": "href", "img": "src", "iframe": "src", "source": "src",
           "video": "src", "audio": "src", "embed": "src", "object": "data"}


def test_external_resources_allowlisted(page: Page) -> None:
    # rel=canonical names the page's own address; the browser doesn't fetch it.
    urls = [u for t in page.tags if (a := LOADERS.get(t.name)) and (u := t.attrs.get(a)) and t.attrs.get("rel") != "canonical"]
    hosts = {h for u in urls if (h := urlparse(u).hostname)}
    assert hosts <= ALLOWED_HOSTS, f"unexpected hosts: {sorted(hosts - ALLOWED_HOSTS)}"


CSS_URL = re.compile(r"""url\(\s*['"]?([^'")\s]+)|@import\s+['"]([^'"]+)""", re.IGNORECASE)


def hosts_of(urls: list[str]) -> set[str]:
    return {h for u in urls if (h := urlparse(u).hostname)}


def test_css_loads_allowlisted(page: Page, script: str) -> None:
    css = [t.text for t in page.find("style")]
    css += [s for t in page.tags if (s := t.attrs.get("style"))]
    css.append(script)  # style strings the script writes into the DOM
    urls = [a or b for c in css for a, b in CSS_URL.findall(c)]
    assert hosts_of(urls) <= ALLOWED_HOSTS, f"unexpected hosts: {sorted(hosts_of(urls) - ALLOWED_HOSTS)}"


def test_srcset_allowlisted(page: Page) -> None:
    urls = [c.split()[0] for t in page.tags if (s := t.attrs.get("srcset")) for c in s.split(",") if c.strip()]
    assert hosts_of(urls) <= ALLOWED_HOSTS


def test_no_external_script_tags(page: Page) -> None:
    assert not [t for t in page.find("script") if "src" in t.attrs]


@pytest.mark.parametrize("api", [r"\bfetch\(", r"XMLHttpRequest", r"\bimport\(", r"WebSocket",
                                 r"sendBeacon", r"EventSource"])
def test_no_network_calls(script: str, api: str) -> None:
    assert not re.search(api, script)
