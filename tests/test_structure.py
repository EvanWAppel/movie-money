"""The page is a well-formed standalone document."""

import re

from conftest import Page


def test_html5_doctype(page: Page) -> None:
    assert page.doctype is not None and page.doctype.lower() == "doctype html"


def test_lang_and_charset(page: Page) -> None:
    (root,) = page.find("html")
    assert root.attrs.get("lang") == "en"
    assert page.find("meta", charset="utf-8")


def test_viewport(page: Page) -> None:
    (vp,) = page.find("meta", name="viewport")
    assert "width=device-width" in (vp.attrs.get("content") or "")


def test_title(page: Page) -> None:
    (title,) = page.find("title")
    assert title.text.strip()


def test_one_h1(page: Page) -> None:
    assert len(page.find("h1")) == 1


def test_script_ids_exist(page: Page, script: str) -> None:
    """Every literal $('id') lookup in the script has a matching element."""
    wanted = set(re.findall(r"\$\('([\w-]+)'\)", script))
    have = {t.attrs["id"] for t in page.tags if t.attrs.get("id")}
    assert wanted, "no $('id') lookups found; did the helper get renamed?"
    assert wanted <= have, f"missing ids: {sorted(wanted - have)}"
