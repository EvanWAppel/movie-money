"""Shared fixtures: the page, parsed once per session."""

import json
import logging
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path

import pytest

log = logging.getLogger(__name__)

PAGE = Path(__file__).resolve().parent.parent / "site" / "index.html"


@dataclass
class Tag:
    name: str
    attrs: dict[str, str | None]
    text: str = ""


@dataclass
class Page(HTMLParser):
    """Flat list of start tags, with the text inside <script>, <style>, <title> and headings."""

    tags: list[Tag] = field(default_factory=list)
    doctype: str | None = None
    _open: Tag | None = None

    def __post_init__(self) -> None:
        super().__init__(convert_charrefs=True)

    def handle_decl(self, decl: str) -> None:
        self.doctype = decl

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = Tag(tag, dict(attrs))
        self.tags.append(t)
        if tag in {"script", "style", "title", "h1", "h2", "h3"}:
            self._open = t

    def handle_endtag(self, tag: str) -> None:
        if self._open and self._open.name == tag:
            self._open = None

    def handle_data(self, data: str) -> None:
        if self._open:
            self._open.text += data

    def find(self, name: str, /, **attrs: str) -> list[Tag]:
        return [
            t
            for t in self.tags
            if t.name == name and all(t.attrs.get(k) == v for k, v in attrs.items())
        ]


def parse(html: str) -> Page:
    p = Page()
    p.feed(html)
    p.close()
    return p


def load_data(page: Page) -> dict:
    """Figures the page renders, from <script type="application/json" id="data">."""
    (block,) = page.find("script", type="application/json", id="data")
    return json.loads(block.text)


@pytest.fixture(scope="session")
def html() -> str:
    log.info("reading %s", PAGE)
    return PAGE.read_text(encoding="utf-8")


@pytest.fixture(scope="session")
def page(html: str) -> Page:
    return parse(html)


@pytest.fixture(scope="session")
def script(page: Page) -> str:
    """The page's executable inline script (not the JSON data block)."""
    (s,) = [t for t in page.find("script") if t.attrs.get("type") is None and "src" not in t.attrs]
    return s.text


@pytest.fixture(scope="session")
def data(page: Page) -> dict:
    return load_data(page)
