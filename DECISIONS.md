# DECISIONS — the Ledger

The durable *why*. One entry per decision with a **real trade-off** — what was chosen, what was rejected, and why. Append-only; newest at the bottom. The agent drafts the entry; the human confirms it.

## D-001 — Host on Cloudflare Pages · 2026-12-23 · confirmed 2026-12-23
**Chose** Cloudflare Pages. **Rejected** Vercel (mondaugen's precedent, with MCP tooling already
connected) and GitHub Pages. **Why:** the evanappel.me DNS zone is already on Cloudflare, so
the custom domain is one step and no third party sits in the path. **Cost:** this session has
no Cloudflare tooling, so setup is manual dashboard work for Evan.

## D-002 — Pages Git integration over wrangler direct upload · 2026-12-23 · confirmed 2026-12-23
**Chose** Git integration: merges to `main` deploy, PRs get preview URLs. **Rejected** `wrangler
pages deploy`. **Why:** no API token to mint, store, or leak, and deploys follow the PR flow.
**Cost:** Cloudflare's GitHub app gets read access to the repo.

## D-003 — Public repo · 2026-12-23 · confirmed 2026-12-23
**Chose** public, as a portfolio piece. **Rejected** private (what project.toml said).
**Mitigation:** standard branch protection on `main` as soon as the repo is created.

## D-004 — Source-link check is opt-in · 2026-12-23 · confirmed 2026-12-23
**Chose** `@pytest.mark.network`, run by hand. **Rejected** running it every time (flaky:
Medium and newspaper mirrors block bots or rot) and dropping it. **Why:** the default suite
stays offline and deterministic, and dead citations still get caught before launch.

## D-005 — Page data in JSON script blocks · 2026-12-23 · confirmed 2026-12-23
**Chose** moving the figures out of inline JS arrays into `<script type="application/json">`
blocks that the page parses at load and pytest reads with stdlib `json`. **Rejected**
regex-scraping the JS arrays. **Why:** the consistency tests read the same data the page
renders, and a formatting change can't silently break them. **Cost:** a one-time refactor of
the inline script; the rendered page must stay identical.

## D-006 — Cloudflare Worker with static assets, replacing Pages · 2026-12-24 · confirmed 2026-12-24
**Supersedes** D-001's Pages choice and D-002's no-token clause. Cloudflare is still the host.
**Chose** a Worker that serves only static files (`wrangler.jsonc` → `assets.directory = ./site`,
no script), connected through Workers Builds: merges to `main` deploy, PRs get preview builds.
**Rejected** Pages, because the dashboard no longer offers a Pages Git flow for new projects
(Evan, 2026-12-24). **Cost:** Workers Builds creates an API token for its own deploys. Cloudflare
holds it; it is never in the repo or the page. The repo gains one config file.

## D-007 — Delete and recreate the repo to scrub leaked `wrangler dev` state · 2026-12-24 · confirmed 2026-12-24
A `git add -A` after a local `wrangler dev` run committed `.wrangler/` (19 files) to the public
`tests` branch. `.wrangler/cache/cf.json` held approximate location and ISP. Review caught it
before merge; `main` was never affected. **Chose** deleting and recreating the repo (day-old,
0 forks, nothing connected yet). **Rejected** force-pushing a rewritten branch, which leaves the
old commit reachable by SHA until GitHub garbage-collects it, and untracking it going forward,
which leaves it in history. **Cost:** PR #1 was reopened fresh. Branch protection was re-applied,
and the old SHA returns 422. `.wrangler/` and `node_modules/` are now in `.gitignore`.

## D-008 — Custom domain is the only URL · 2026-12-24 · confirmed 2026-12-24
**Chose** `workers_dev: false` and `preview_urls: false` in `wrangler.jsonc`, so
`movie-money.evanappel.me` is the only address. **Rejected** leaving them to the dashboard
switch: `wrangler deploy` re-enabled `workers.dev` on the first build, which curl confirmed.
**Cost:** no PR previews. Check changes locally instead. Workers Builds preview builds are switched
off in the dashboard too. `wrangler preview` needs a `previews` block in the config, and the first
PR build failed without one (build 055efa56, 2026-12-24).

## D-009 — Funding chart rebuilt around one sourced example · 2026-12-24 · confirmed 2026-12-24
**Chose** replacing the four "share of an independent budget" ranges (15–40%, 10–40%, 10–20%,
20–60%) with *The Hollywood Reporter*'s worked $10M film (2006): 40% equity, 30% pre-sales, 20%
gap loan, 10% tax breaks. The checks shown next to it are sourced too: banks rarely exceed 20%
(THR), US incentives up to 15–25% (WIPO 2023), survey averages (Stephen Follows 2014).
**Rejected** keeping the ranges labelled as rough, and dropping the bars. **Why:** every
traceable version of the ranges led back to content-marketing blogs (Vitrina and similar).
**Also:** the Medium (410) and georgia.org (Cloudflare-blocked) citations are replaced by
*Variety* 2005 and Georgia's 2023 tax-incentive evaluation. The wording now matches them: half of
each film Legendary co-financed, over five years; no annual cap "for film and TV".

## D-010 — "Hollywood Accounting" art direction · 2026-12-24 · confirmed 2026-12-24
**Chose** a new art direction: a studio ledger crossed with cinema. Ruled ledger paper, tabular
mono figures, black and red ink (red for losses and money owed), rubber-stamp marks, ticket and
receipt objects. **Rejected** refining the existing marquee look, cut-paper title design, and
dark end-credits. **Why:** "Hollywood accounting" is the page's punchline, so the form carries
the argument. Copy touched up in VOICE.md's Essayistic register, with facts unchanged.

## D-011 — Headless screenshots for visual checks · 2026-12-24 · confirmed 2026-12-24
**Chose** Playwright's own headless Chromium, run from the scratchpad, to render and inspect the
redesign at desktop and phone widths in light and dark. **Rejected** designing blind and asking
per check. **Why:** curl, logs and tests can't judge visual design. It never touches Evan's
Chrome, which is what the no-browser rule protects. Scoped to visual checks; behaviour is still
verified by tests and jsdom.
