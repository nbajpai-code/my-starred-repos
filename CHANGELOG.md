# Changelog

All notable changes to **my-starred-repos** are documented in this file.
This project follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-25

### Added
- **Offline Starred Catalog Health & Duplicate Analyzer (`scripts/star_analytics.py`, #67):** Scans `STARRED-INDEX.md` and curated category catalogs for unique repositories, duplicate mentions, top owners, and SHA-256 catalog digest.
- **Offline TF-IDF ArXiv Paper Relevance Ranker (`scripts/paper_ranker.py`, #68):** Ranks AI/Cloud/Networking/Security ArXiv papers by smoothed TF-IDF relevance to build focused reading queues.
- **Pytest, Ruff, Bandit CI & Automated Release Workflow (`.github/workflows/ci.yml`, `.github/workflows/release.yml`):** Added unit testing, SAST gates, and tag-triggered releases publishing `starred-catalog-health.json` and `SHA256SUMS.txt`.
