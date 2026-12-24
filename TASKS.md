# TASKS — movie-money

`[ ]` todo · `[~]` in progress · `[x]` done · `[!]` blocked.

All groups run **linear**. G2's tasks are separate test files, but every fix lands in the same
`site/index.html`, so they aren't independent enough to fan out.

## G1 — Scaffold
- [x] T-01 `uv init` (no package), `uv add --dev pytest ruff ty`, prek hooks (ruff, ty, pytest)
- [x] T-02 `tests/conftest.py` fixtures: page source, parsed HTML, inline script text

## G2 — Tests + fixes (TDD)
- [x] T-03 Structure tests
- [x] T-04 Asset-allowlist tests
- [x] T-05 No-artifact-leftovers test → remove `claude:search` meta and `window.claude` hook
- [x] T-06 Internal-consistency tests (T3 flow, four budgets, box-office waterfall)
- [x] T-07 Source-link check, `@pytest.mark.network`

## G3 — Ship
- [x] T-08 Create public repo `EvanWAppel/movie-money`, push, apply branch protection *(recreated 2026-12-24, D-007)*
- [x] T-09 Connect the repo to a Cloudflare Worker via Workers Builds *(Evan — BLOCKED.md)*
- [x] T-10 Add the custom domain `movie-money.evanappel.me` to the Worker *(Evan — BLOCKED.md)*
- [x] T-11 Verify with curl, update `project.toml` `[deploy]`, refresh the domain atlas *(HTTP→HTTPS redirect waits on Evan: BLOCKED.md)*
