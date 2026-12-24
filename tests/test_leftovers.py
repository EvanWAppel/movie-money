"""No claude.ai artifact plumbing survives on the standalone site."""

from conftest import Page


def test_no_claude_meta(page: Page) -> None:
    assert not [t for t in page.find("meta") if (t.attrs.get("name") or "").startswith("claude:")]


def test_no_window_claude(html: str) -> None:
    assert "window.claude" not in html
