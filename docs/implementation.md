# KServe Yearbook — implementation notes

**Every contribution counts. Every contributor belongs.**

An independent community prototype celebrating the people behind KServe. It is not an official KServe service until the community approves it.

- A single static page with GitHub-handle lookup, one automatically personalized share card.
- A 1080 × 1350 PNG generated locally in the browser; no accounts, backend, image archive, or AI service.
- New contributor cohort, top 20 merged-PR authors and reviewers, and annual project totals.
- Daily December snapshots and direct Pages deployment; off-season publication is disabled.

## Quick start

Python 3.10+, Node.js (syntax checks only), Git and a GitHub API token for collection. The frontend has no npm dependencies.

```sh
make test
make demo
make preview
# open http://localhost:8080/?user=new-contributor
# or: ?user=demo-maintainer
```

The demo is explicitly labelled and fictional. Never publish demo data. For actual data, run `GH_TOKEN=... make collect` (use an environment-provided credential, not a token committed to source).

## GitHub Pages

Set Settings → Pages → Source → GitHub Actions. The workflow is scheduled daily at 12:00 UTC in December (December 1–31). It collects from January 1 UTC to runtime; the cutoff is displayed. In December, pushes to main affecting the website, collector, tests, Makefile, or workflow and manual runs also trigger deployment. The first publishing run on a UTC date collects GitHub activity; later runs on that date reuse the exact same validated snapshot from GitHub Actions cache. A cache miss (expiry, eviction, or unavailable cache) triggers collection; no older date is used. If an incompatible collector/schema change needs fresh data immediately, bump the cache version in the workflow. The cache contains only current edition JSON and minimal history JSON, not raw API responses, and is not a permanent archive.

From January 1 through November 30 UTC, the publication-window job blocks all collection, archival updates and deployment, including push and manual triggers. The previously published Yearbook stays online. The optional manual year input accepts the current UTC year only during December. The last successful December snapshot becomes the annual record (normally December 31 at the daily collection time); later contributions that day are intentionally outside the reporting cutoff. If GitHub delays or misses a scheduled run, the previous successful snapshot remains available.

The GitHub Actions token is read-only during collection/build, `contents: write` only in archive/heartbeat jobs, and `pages: write` plus `id-token: write` only in deploy. No bot app, PAT, automated PR, or main-branch write is needed. The release archive is `yearbook-YYYY/history.json`. Only the cohort, two top-20 boards, project totals, and edition metadata are retained across years. The site's current-edition personal JSON is replaced annually. PNGs are never stored. Historical personal links are not guaranteed to remain reconstructible.

GitHub may disable schedules after 60 days without repository activity. A lightweight monthly scheduled heartbeat writes only a date to the dedicated `yearbook-automation-heartbeat` branch (not main), January through November; it does not collect or deploy, and cannot guarantee availability if GitHub suspends schedules for other reasons. Remove it if the repository has another verified keepalive mechanism.

The deployment workflow sets absolute Open Graph and Twitter image URLs from the repository owner and name. For a custom Pages domain, set the repository variable `YEARBOOK_PUBLIC_URL`.

## Metrics and safeguards

The configured scope is kserve/kserve, kserve/website, kserve/community. The first observed merged PR across those repositories determines the newcomer cohort; that is not a claim about all prior forms of contribution. Historical PR metadata is read to identify that cohort but not retained. Current-year merged and opened PRs use their respective timestamps. Reviews count unique reviewer–PR pairs with submitted reviews or positive Prow commands, excluding bots/self-reviews. Prow commands indicate review participation, not proof of maintainer authority. Review credits are not a proxy for quality. New authors reviewed is not proof of mentorship; it is a transparent proxy for the celebratory Community Mentor badge. Component matches use configurable path patterns. Tied ranking is competition ranking; top-percent awards use the entire tie group (conservative), and boards use handle as deterministic tie-break for the top 20 display. Rank applies only to active participants in the named metric.

Release credits are conservative: each in-year merge is associated with the first in-window stable release whose Git tag contains that merge commit. If Git reachability cannot be verified, release credits are hidden. Backports are identifiable as separate PRs; this MVP counts them as such rather than asserting patch equivalence. Cross-repo PRs are distinct.

The collector fails rather than publishing partial GraphQL results or empty data. The static browser UI never receives API credentials. Only public GitHub activity is used. Profile pictures are fetched on demand with initials fallback. Test fixtures are fictional and ignored by deployment.

## LinkedIn sharing

Download PNG saves the personalized poster. Share on LinkedIn opens the regular post composer with best-effort caption prefill and hashtags, without links in the caption. The sharing area explains how to use LinkedIn's photo control to attach the saved PNG, review the post, and publish. Downloads are explicit. No OAuth, external SDK, clipboard image sharing, or server-side image storage is needed. Incoming tracking parameters are stripped from personal links. The user remains in control of publishing.

## Personalized share cards

The browser selects the card story automatically from current-edition data. First-time merged-PR authors receive a first-milestone story, regardless of rank. Other contributors with a qualifying top-10% metric rank (at least 10 eligible people) or any of Pillar of KServe, Review Champion, Community Mentor, Master Architect or Release Champion receive an impact-focused story. Everyone else receives a collaboration and participation story. These are internal presentation choices, not new contributor ranks. One personal URL per contributor; old `view` query parameters are ignored.

The KServe logo is the unmodified [color icon from KServe artwork](https://github.com/kserve/artwork/blob/a0ddbc2c3fd8abeb90cfc155f85faafd56f0e4fc/icon/color/k-serve-icon-color.svg), subject to [Linux Foundation trademark guidelines](https://www.linuxfoundation.org/trademark-usage). The card and site identify KServe as a CNCF project, not the Yearbook as an official CNCF publication. Project links: https://kserve.github.io/website/ and https://www.cncf.io/projects/kserve/. The CNCF project URL is linked on the website and printed on each PNG.

## Achievement rules

The 12 named achievement rules (plus Open Source Explorer participation fallback) live in `collector/achievements.py`. They are exported to the current edition as a public catalog and displayed on the website. Every earned badge is displayed in the personal view; the first three in catalog priority order appear on the share PNG. Titles are playful activity recognitions, not formal governance roles, verified expertise, or a quality score.

Bug Hunter is based on bug-labelled issues opened or bug-labelled PRs merged in the period, using the labels visible at collection time (not historical label events). Master Architect uses merged PR file-path categories as a proxy for architectural work. Release Champion requires verified release reachability. Rank-based awards use conservative tie handling. All criteria are deterministic and can be reviewed or updated before a subsequent annual edition.

## Structure

- `collector/config.json`: repositories and file-path component mapping
- `collector/collect.py`: paginated GitHub GraphQL and release collection
- `collector/aggregate.py`: deterministic metrics, badges and leaderboard
- `site/`: single-page HTML/CSS/JS and canvas PNG renderer
- `tests/`: pure analytics unit tests and local demo
- `.github/workflows/yearbook.yml`: annual build, archive and Pages deployment

Apache-2.0. KServe naming is used for the community prototype; official branding and transfer require community approval.
