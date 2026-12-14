# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Repository setup: README, `.gitignore`, `.gitattributes`, learning log and changelog.
- Python environment managed with uv: `pyproject.toml`, `uv.lock`, `.python-version` (Python 3.12), with `dev` and `explore` dependency groups.
- Code quality: ruff configuration and pre-commit hooks (file checks, ruff, gitleaks secret detection, nbstripout).
- Architecture Decision Records and their template: 0001 Sirene from monthly stock files, 0002 personal-data filtering at ingestion, 0003 uv workspace, 0004 SQL-first exploration.

### Removed
- `CLAUDE.md` and `.claude/` from version control: they are local working files.
