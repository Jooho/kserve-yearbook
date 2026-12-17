# KServe Yearbook

**Every contribution counts. Every contributor belongs.**

A community-driven yearbook celebrating the people behind KServe.

[Discover your year →](https://jooho.github.io/kserve-yearbook/)

## Features

- Personalized contribution posters with achievements and collaborators.
- Recognition for first-time contributors and top contributors.
- Downloadable PNGs for sharing on LinkedIn.
- Annual community history, automatically published on December 1.

## Quick start

Requires Python 3.10+ and Node.js. No frontend dependencies.

```sh
make test
make demo
make preview
```

Open http://localhost:8080/ to try fictional demo data.

## Deployment

Enable **GitHub Actions** as the GitHub Pages source and run the yearbook workflow. Annual snapshots are published automatically; only minimal historical community data is retained.

See [implementation notes](docs/implementation.md) for collection, achievement rules, deployment and sharing details.

Apache-2.0 · Independent community prototype.
