# KServe Yearbook

**Every contribution counts. Every contributor belongs.**

A community-driven yearbook celebrating the people behind KServe.

[Discover your year →](https://jooho.github.io/kserve-yearbook/)

## Features

- Personalized contribution posters with achievements and collaborators.
- Recognition for first-time contributors and top contributors.
- Downloadable PNGs for sharing on LinkedIn.
- Annual community history, automatically refreshed throughout December.

## Quick start

Requires Python 3.10+ and Node.js. No frontend dependencies.

```sh
make test
make demo
make preview
```

Open http://localhost:8080/ to try fictional demo data.

## Deployment

Enable **GitHub Actions** as the GitHub Pages source.

- **Dec 1–31:** automatically collect and publish daily at 12:00 UTC; reuse the same day's snapshot for subsequent deployments.
- **Jan 1–Nov 30:** no collection or publishing, including pushes and manual runs. The latest Yearbook stays online.
- The last successful December snapshot is preserved as the annual record; only minimal community history is archived.

See [implementation notes](docs/implementation.md) for collection, achievement rules, deployment and sharing details.

Apache-2.0 · Independent community prototype.
