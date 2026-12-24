# PRD — movie-money

## What it is

A single-page interactive explainer on film finance: Terminator 3's money flow, four leaked
budgets, Sahara's receipt, tax credits, the blockbuster box-office waterfall, and an
indie-film recoupment calculator. One static file, `site/index.html`, imported from a
claude.ai artifact.

## Goal

Live at **https://movie-money.evanappel.me** by end of the weekend (2026-12-27).

## Requirements (from interview, 2026-12-23)

| Area | Decision |
|---|---|
| Host | Cloudflare Worker serving static assets from `site/` (D-006; was Pages) |
| Deploy | Workers Builds: merges to `main` deploy, PRs get preview builds. `wrangler.jsonc` points assets at `./site`; no build command. |
| Repo | `EvanWAppel/movie-money`, **public**, standard branch protection on `main` |
| Content | Ship as-is. Figures already checked by Evan, so tests check internal consistency only, not truth. |
| Cleanup | Remove claude.ai leftovers (`claude:search` meta, `window.claude?.hot` hook). A test keeps them out. |
| Tests | pytest, offline by default. Source-link check runs opt-in with `pytest -m network`. |

## Test suite (default, offline)

1. **Structure:** doctype, `lang`, `<title>`, viewport meta, exactly one `<h1>`, and every
   element id the script looks up (`$('…')`) exists.
2. **Asset allowlist:** external resources come only from `fonts.googleapis.com` /
   `fonts.gstatic.com`. No `fetch`, no other script origins.
3. **No artifact leftovers:** no `claude:` meta, no `window.claude`.
4. **Internal consistency:** the Terminator 3 sources and the spending each sum to the
   stated total, each of the four budgets' lines sum to its stated total, and the
   box-office waterfall steps follow from one another.

Opt-in: **link check:** every cited source URL answers with < 400 (`-m network`).

## Phase 2 (2026-12-24): sources + redesign

- Replace the weak citations; rebuild the unsourced funding ranges around a sourced example (D-009).
- New art direction, "Hollywood Accounting" (D-010): a ledger-and-cinema look, impressive to a
  graphic designer. It keeps light and dark modes, phone layout, reduced motion and keyboard access.
- Copy touched up in VOICE.md's Essayistic register; facts unchanged.
- Share card and favicon. Visual checks via headless screenshots (D-011).

## Out of scope for launch

Content or design revisions, analytics, a CSP/security-headers file, any backend.

## Done when

- `uv run pytest -q`, `ruff check`, and `ty check` pass; `pytest -m network` run once and
  reviewed.
- `curl -sI https://movie-money.evanappel.me` → 200 over TLS, and the body is the current page.
- `project.toml` `[deploy]` updated and the domain atlas refreshed.
