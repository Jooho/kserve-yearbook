# KServe Yearbook

**Every contribution counts. Every contributor belongs.**

An independent community prototype celebrating the people behind KServe. It is not an official KServe service until the community approves it.

- A single static page with GitHub-handle lookup, one automatically personalized share card.
- A 1080 × 1350 PNG generated locally in the browser; no accounts, backend, image archive, or AI service.
- New contributor cohort, top 20 merged-PR authors and reviewers, and annual project totals.
- Annual December 1 UTC snapshot and direct Pages deployment, with manual refresh support.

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

Set Settings → Pages → Source → GitHub Actions. Run **Build and publish annual Yearbook** manually or wait for the annual schedule. The first workflow commit also triggers the initial build. The schedule collects from January 1 UTC to runtime, not the entire future year; the cutoff is displayed. Pushes to main affecting the website, collector, tests, Makefile, or workflow also run the build and deploy. The first publishing run on a UTC date collects GitHub activity, and later runs on that date restore the exact same validated snapshot from GitHub Actions cache, then rebuild and deploy the updated site. Manual runs follow the same daily cache policy. A cache miss (including expiration, eviction, or an unavailable cache) triggers collection; no older date is used. This does not add a daily schedule. If an incompatible collector/schema change needs fresh data immediately, bump the cache version in the workflow. The cache contains only the current generated edition JSON and minimal history JSON, not raw API responses; it is temporary and subject to GitHub cache eviction, not an annual archive. An optional year input accepts the current year only so the current site is not accidentally replaced by historical data.

The GitHub Actions token is read-only during collection/build, `contents: write` only in archive/heartbeat jobs, and `pages: write` plus `id-token: write` only in deploy. No bot app, PAT, automated PR, or main-branch write is needed. The release archive is `yearbook-YYYY/history.json`. Only the cohort, two top-20 boards, project totals, and edition metadata are retained across years. The site's current-edition personal JSON is replaced annually. PNGs are never stored. Historical personal links are not guaranteed to remain reconstructible.

GitHub may disable schedules after 60 days without repository activity. A lightweight monthly scheduled heartbeat writes only a date to the dedicated `yearbook-automation-heartbeat` branch (not main); it does not collect or deploy, and cannot guarantee availability if GitHub suspends schedules for other reasons. Remove it if the repository has another verified keepalive mechanism.

## Metrics and safeguards

The configured scope is kserve/kserve, kserve/website, kserve/community. The first observed merged PR across those repositories determines the newcomer cohort; that is not a claim about all prior forms of contribution. Historical PR metadata is read to identify that cohort but not retained. Current-year merged and opened PRs use their respective timestamps. Reviews count unique reviewer–PR pairs with submitted reviews or positive Prow commands, excluding bots/self-reviews. Prow commands indicate review participation, not proof of maintainer authority. Review credits are not a proxy for quality. New authors reviewed is not proof of mentorship; it is a transparent proxy for the celebratory Community Mentor badge. Component matches use configurable path patterns. Tied ranking is competition ranking; top-percent awards use the entire tie group (conservative), and boards use handle as deterministic tie-break for the top 20 display. Rank applies only to active participants in the named metric.

Release credits are conservative: each in-year merge is associated with the first in-window stable release whose Git tag contains that merge commit. If Git reachability cannot be verified, release credits are hidden. Backports are identifiable as separate PRs; this MVP counts them as such rather than asserting patch equivalence. Cross-repo PRs are distinct.

The collector fails rather than publishing partial GraphQL results or empty data. The static browser UI never receives API credentials. Only public GitHub activity is used. Profile pictures are fetched on demand with initials fallback. Test fixtures are fictional and ignored by deployment.

## LinkedIn sharing

Experimental Open Graph pilot: GitHub Actions generates a single landscape JPEG and static metadata page for Jooho under `preview/jooho/` in the current Pages artifact only. This is a test of LinkedIn link previews, not an attached photo post. The usual portrait PNG and main share button are unchanged. No pilot output is committed or archived; future editions skip the pilot when the handle is absent.

The LinkedIn button downloads the locally rendered PNG, copies the editable, personalized English caption to the clipboard (where permitted), and opens LinkedIn's regular post composer in a new tab with best-effort caption prefill. The composer URL parameters are not a documented LinkedIn API and may be ignored; paste the copied caption if needed and add the downloaded PNG using the media button, or open Start a post if the composer does not open. Suggested text focuses on community participation and qualitative contribution types, without repeating the metrics or badges already in the PNG, and includes hashtags; a separate Copy LinkedIn caption button is available. True LinkedIn account mentions require manual selection in LinkedIn. Browsers that support the Web Share API with PNG files also offer device sharing, where users can choose an installed app. No LinkedIn login, OAuth token, external SDK, or server-side image storage is required by the Yearbook. The website cannot automatically attach a PNG to LinkedIn's web composer; that requires a separate authorized integration. If LinkedIn generates a link preview from the caption, remove it before adding the PNG. Personal links are built from the current origin and path plus only the GitHub handle (`user`); incoming campaign parameters, other query parameters and fragments are stripped before sharing. The user remains in control of publishing.

## Personalized share cards

The browser selects the card story automatically from current-edition data. First-time merged-PR authors receive a first-milestone story, regardless of rank. Other contributors with a qualifying top-10% metric rank (at least 10 eligible people) or any of Pillar of KServe, Review Champion, Community Mentor, Master Architect or Release Champion receive an impact-focused story. Everyone else receives a collaboration and participation story. These are internal presentation choices, not new contributor ranks. One personal URL per contributor; old `view` query parameters are ignored.

The KServe logo is the unmodified [color icon from KServe artwork](https://github.com/kserve/artwork/blob/a0ddbc2c3fd8abeb90cfc155f85faafd56f0e4fc/icon/color/k-serve-icon-color.svg), subject to [Linux Foundation trademark guidelines](https://www.linuxfoundation.org/trademark-usage). The card and site identify KServe as a CNCF project, not the Yearbook as an official CNCF publication. Project links: https://kserve.github.io/website/ and https://www.cncf.io/projects/kserve/. The CNCF project URL is also included in the generated caption and printed on each PNG.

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
