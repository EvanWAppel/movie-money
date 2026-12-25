"""The page's figures agree with each other and with the totals its prose states.

This checks arithmetic, not truth: the figures themselves were checked against sources by Evan.
"""

import re

import pytest
from pytest import approx

T3_TOTAL = 187.3  # "Terminator 3 cost $187.3 million"


def money(row: list) -> float:
    return row[1]


def test_t3_total_stated(html: str, script: str) -> None:
    assert "Terminator 3 cost $187.3 million" in script
    assert "its budget was $187.3 million" in html


def test_t3_sources_sum_to_budget(data: dict) -> None:
    assert sum(map(money, data["flow_in"])) == approx(T3_TOTAL)


def test_t3_spending_sums_to_budget(data: dict) -> None:
    assert sum(map(money, data["flow_out"])) == approx(T3_TOTAL)


def test_t3_reported_sources_match_footer(html: str, data: dict) -> None:
    reported = [r for r in data["flow_in"] if r[0] != "Not reported"]
    (unreported,) = [r for r in data["flow_in"] if r[0] == "Not reported"]
    assert sum(map(money, reported)) == approx(160)
    assert "sources add up to $160 million" in html
    assert f"the last ${money(unreported):g} million" in html


def test_t3_presales_match_hero(html: str, data: dict) -> None:
    presales = [r for r in data["flow_in"] if r[0] in {"Sony", "Warner Bros.", "Toho-Towa"}]
    assert len(presales) == 3
    assert sum(map(money, presales)) == approx(149)
    assert "committed $149 million" in html


def test_t3_budget_column_matches_flow(data: dict) -> None:
    """The four-budget table's Terminator 3 column totals the same as the flow diagram."""
    col = [f[0] for f in data["budget_films"]].index("Terminator 3") + 1
    assert sum(r[col] or 0 for r in data["budget_lines"]) == approx(T3_TOTAL)


@pytest.mark.parametrize("film", ["Unbreakable", "Tomb Raider 2", "Terminator 3", "Spider-Man 2"])
def test_budget_lines_round_to_stated_total(data: dict, film: str) -> None:
    films = [f[0] for f in data["budget_films"]]
    label = data["budget_films"][films.index(film)][1]  # e.g. "2000, $74M"
    m = re.search(r"\$(\d+)M$", label)
    assert m, label
    col = films.index(film) + 1
    total = sum(r[col] or 0 for r in data["budget_lines"])
    assert round(total) == int(m.group(1)), f"{film}: lines sum to {total}, label says {label}"


def test_box_office_waterfall_chains(data: dict) -> None:
    """Each subtraction step lands where the next bar starts."""
    rows = {r[0]: r for r in data["box_office"]}
    tickets = money(rows["Tickets sold worldwide"])
    kept = rows["Kept by cinemas and sales taxes"]
    studio = money(rows["Reaches the studio"])
    marketing = rows["Spent marketing the cinema release"]
    left = money(rows["Left from cinemas"])
    assert tickets - money(kept) == approx(studio)
    assert kept[2] == approx(studio)  # bar offset
    assert studio - money(marketing) == approx(left)
    assert marketing[2] == approx(left)


def test_box_office_bar_scale_is_ticket_total(script: str, data: dict) -> None:
    """Bars are drawn as a percentage of worldwide tickets; the divisor must match."""
    tickets = money(data["box_office"][0])
    assert f"/{tickets / 100:g}" in script


def test_t3_script_constants_match_data(script: str, data: dict) -> None:
    """The flow's ribbon scale (T) and the "% of the budget" divisor are typed into the script."""
    total = sum(map(money, data["flow_in"]))
    assert f"T={total:g};" in script
    assert f"Math.round(v/{total / 100:g})" in script


def test_budget_bar_scales_cover_largest_value(script: str, data: dict) -> None:
    """Budget bars divide by fixed maxima; a bigger figure would draw past 100% width."""
    m = re.search(r"usd\?v/(\d+(?:\.\d+)?)\*100:p/(\d+(?:\.\d+)?)\*100", script)
    assert m, "budget bar scale expression not found"
    usd_scale, share_scale = map(float, m.groups())
    lines, cols = data["budget_lines"], range(1, len(data["budget_films"]) + 1)
    totals = {c: sum(r[c] or 0 for r in lines) for c in cols}
    cells = [(r[c], r[c] / totals[c] * 100) for r in lines for c in cols if r[c] is not None]
    assert max(v for v, _ in cells) <= usd_scale
    assert max(p for _, p in cells) <= share_scale


def test_example_stack_is_thr_10m_film(data: dict) -> None:
    """THR 2006: $4M equity, $3M pre-sales, $2M gap, $1M tax breaks on a $10M film."""
    stack = {r[0]: r[1] for r in data["example_stack"]}
    assert stack == {"Investors' equity": 4, "Pre-sales to distributors": 3, "Gap loan from a bank": 2, "Tax breaks": 1}


def test_who_example_column_matches_stack(data: dict) -> None:
    """Each funder's budget figure is its slice of the sourced $10M example, or blank."""
    stack = {r[0]: r[1] for r in data["example_stack"]}
    funder = {"Private investors": "Investors' equity", "Distributors": "Pre-sales to distributors",
              "Banks": "Gap loan from a bank", "Governments": "Tax breaks"}
    slices = {who: stack[part] for who, part in funder.items()}
    for name, example, *_ in data["who"]:
        if name in slices:
            v = slices[name]
            assert example == f"${v}M of $10M ({v * 10}%)", name
        else:
            assert example == "", name


def test_hero_totals_row_matches_flow(html: str, data: dict) -> None:
    """The ledger's double-ruled totals print both sums; the stamp says they balance."""
    sources, uses = (sum(map(money, data[k])) for k in ("flow_in", "flow_out"))
    assert sources == approx(uses) == approx(T3_TOTAL)
    assert f"Total sources<b>${T3_TOTAL}M</b>" in html
    assert f"Total uses<b>${T3_TOTAL}M</b>" in html
