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


def test_calculator_ids_exist(page: Page, script: str) -> None:
    """Sliders and their outputs are looked up as $(i) and $('o-'+i) over the keys of S."""
    m = re.search(r"const S=\{([^}]*)\}", script)
    assert m, "calculator state S not found"
    assert "$(i)" in script and "$('o-'+i)" in script, "slider lookups changed; update this test"
    keys = re.findall(r"(\w+):", m.group(1))
    have = {t.attrs["id"] for t in page.tags if t.attrs.get("id")}
    assert keys
    missing = [i for k in keys for i in (k, f"o-{k}") if i not in have]
    assert not missing, f"missing ids: {missing}"


def test_preset_buttons_get_the_ids_they_are_looked_up_by(script: str) -> None:
    """$('p'+i) finds buttons the script itself creates from PR."""
    assert "$('p'+i)" in script
    assert 'PR.map(([n],i)=>`<button id="p${i}"' in script
