"""Citations come from sources a script can reach and that state the figures (D-009)."""

from urllib.parse import urlparse

import pytest

# Dead (410) or bot-walled, and the ranges they backed had no traceable origin.
RETIRED_HOSTS = {"medium.com", "vitrina.ai", "georgia.org"}

REQUIRED = [
    "https://variety.com/2005/film/markets-festivals/legendary-soups-up-pic-presence-1117931953/",
    "https://www.hollywoodreporter.com/business/business-news/fall-supergap-141176/",
    "https://stephenfollows.com/film-financing-come",
    "https://open.ga.gov/openga/report/downloadFile?rid=30438",
    "https://tind.wipo.int/record/48199/files/wipo-pub-econstat-wp-74-en-ip-assets-and-film-finance-a-primer-on-standard-practices-in-the-u-s.pdf",
]


def test_no_retired_sources(data: dict) -> None:
    hosts = {(urlparse(r[2]).hostname or "").removeprefix("www.") for r in data["sources"]}
    assert not hosts & RETIRED_HOSTS


@pytest.mark.parametrize("url", REQUIRED)
def test_new_source_cited(data: dict, url: str) -> None:
    assert url in [r[2] for r in data["sources"]]


def test_legendary_wording_matches_variety(data: dict) -> None:
    (studios,) = [w for w in data["who"] if w[0] == "Studios"]
    text = " ".join(map(str, studios))
    assert "co-financed" in text and "over five years" in text


def test_georgia_cap_is_qualified(data: dict) -> None:
    (ga,) = [c for c in data["credits"] if c[0] == "Georgia"]
    assert "No annual cap for film and TV" in ga[2]


def test_thr_example_called_hypothetical(html: str) -> None:
    """THR's $10M film is illustrative ("if a movie costs $10 million"), not a real production."""
    assert "a hypothetical $10 million film" in html


def test_georgia_report_credits_its_author(data: dict) -> None:
    (row,) = [r for r in data["sources"] if "open.ga.gov" in r[2]]
    assert row[1].startswith("Georgia State University")
