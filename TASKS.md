# TASKS — movie-money

`[ ]` todo · `[~]` in progress · `[x]` done · `[!]` blocked.

All groups run **linear**. G2's tasks are separate test files, but every fix lands in the same
`site/index.html`, so they aren't independent enough to fan out.

## G1 — Scaffold
- [x] T-01 `uv init` (no package), `uv add --dev pytest ruff ty`, prek hooks (ruff, ty, pytest)
- [x] T-02 `tests/conftest.py` fixtures: page source, parsed HTML, inline script text

## G2 — Tests + fixes (TDD)
- [ ] T-03 Structure tests
- [ ] T-04 Asset-allowlist tests
- [ ] T-05 No-artifact-leftovers test → remove `claude:search` meta and `window.claude` hook
- [ ] T-06 Internal-consistency tests (T3 flow, four budgets, box-office waterfall)
- [ ] T-07 Source-link check, `@pytest.mark.network`

## G3 — Ship
- [ ] T-08 Create public repo `EvanWAppel/movie-money`, push, apply branch protection *(needs Evan's go-ahead)*
- [!] T-09 Connect the repo to Cloudflare Pages *(Evan — BLOCKED.md)*
- [!] T-10 Add the custom domain `movie-money.evanappel.me` in Pages *(Evan — BLOCKED.md)*
- [ ] T-11 Verify with curl, update `project.toml` `[deploy]`, refresh the domain atlas
