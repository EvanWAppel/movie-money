"""Text colours meet WCAG AA (4.5:1) on every background they sit on, in light and dark."""

import re

import pytest

TEXT = ["--ink", "--soft", "--red"]
GROUNDS = ["--paper", "--paper-2", "--card"]


def tokens(html: str) -> dict[str, tuple[str, str]]:
    """`--name:light-dark(#light,#dark)` pairs from the stylesheet's :root."""
    return {n: (a, b) for n, a, b in re.findall(r"(--[\w-]+):light-dark\((#[0-9a-f]{6}),(#[0-9a-f]{6})\)", html)}


def luminance(hex_: str) -> float:
    def ch(c: int) -> float:
        c2 = c / 255
        return c2 / 12.92 if c2 <= 0.03928 else ((c2 + 0.055) / 1.055) ** 2.4
    r, g, b = (int(hex_[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(a: str, b: str) -> float:
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


@pytest.mark.parametrize("fg", TEXT)
@pytest.mark.parametrize("bg", GROUNDS)
@pytest.mark.parametrize("mode", [0, 1], ids=["light", "dark"])
def test_text_tokens_pass_aa(html: str, fg: str, bg: str, mode: int) -> None:
    t = tokens(html)
    assert contrast(t[fg][mode], t[bg][mode]) >= 4.5, f"{fg} on {bg}"


def test_faint_is_never_text(html: str) -> None:
    """--faint is for rules and leaders only; it fails AA as a text colour."""
    assert not re.search(r"(?<![-\w])color:var\(--faint\)", html)
