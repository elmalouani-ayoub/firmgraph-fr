---
type: adr
number: "0003"
status: accepted
date: 2026-12-12
supersedes:
superseded_by:
---

# 0003 — Manage the Python environment with uv, in a single workspace

## Context

FirmGraph will hold several Python projects in one repository: the ingestion code (`ingestion`, v0.3), the graph loader (`graph`, v0.9) and the Streamlit demo (`app`, v0.10), plus Python tools that are not part of the code: dbt, ruff, pytest, pre-commit, and DuckDB for the v0.1 exploration.

This code runs in several places: my Windows PC, GitHub Actions (Linux), AWS Lambda (Linux, one fixed Python version) and a Docker image on ECS Fargate. All of them must get **the same versions** of every package, or a bug can appear in one place and not in another.

Managing this with the classic tools means several of them, each covering one job: pyenv or the python.org installer for Python itself, `venv` for the environment, `pip` to install packages, pip-tools or Poetry to lock versions, pipx for command-line tools.

## Decision

Use **uv** for everything related to Python:
- the Python version, pinned to 3.12 in `.python-version`, a version supported by Lambda, dbt and the Docker base images;
- one environment (`.venv`) and one lockfile (`uv.lock`) for the whole repository, which is a **uv workspace**: each Python project becomes a member with its own `pyproject.toml`;
- development tools in dependency groups of the root project: `dev` (ruff, pytest, pre-commit), `explore` (DuckDB, pandas, Jupyter), later `dbt`;
- packages are only added with `uv add` and commands run with `uv run`, never with `pip install`.

`pyproject.toml`, `uv.lock` and `.python-version` are committed.

## Alternatives considered

- **pip + venv + pip-tools**: rejected. Three tools to combine by hand, no workspace concept, and much slower installs, which matters when CI rebuilds the environment on every run.
- **Poetry**: rejected. It locks versions well, but does not install Python itself, is slower, and its workspace support relies on plugins.
- **conda**: rejected. Heavy, built mainly for scientific stacks with non-Python dependencies, which FirmGraph does not need; and it is not what Lambda or the usual data engineering CI use.
- **One separate environment per folder** (`ingestion`, `graph`, `app`): rejected. Members would drift to different versions of the same package (boto3, pyarrow), and sharing code between them would require publishing an internal package.

## Consequences

- \+ Reproducibility: `uv sync` rebuilds exactly the same environment on any machine, in CI and in builds, from `uv.lock`.
- \+ One tool and a handful of commands instead of five tools; uv is also much faster than pip.
- \+ Consistent versions across members, and code shared between them without packaging (members are installed in editable mode).
- \+ Small deployment packages: `uv export --package <member>` produces the dependencies of one member only, for a Lambda zip or a Docker image.
- \+ The extension modules (AI agent, risk model, API) plug in as new members.
- − One version of each package for the whole repository: if a future module (the ML model, for example) needs a version that conflicts with a Lambda's, it will have to leave the workspace.
- − One Python version for every member: changing it means checking Lambda, dbt and every library first.
- − Discipline required: a package installed with `pip install` is not in `uv.lock` and breaks reproducibility.
- − uv is a recent tool from a single company. Mitigation: `uv export` writes a standard `requirements.txt`, so leaving uv would not mean starting over.

## References

- Roadmap, v0.1 (local environment) and the uv guide in the project documentation
- [ADR 0004](0004-sql-first-data-exploration.md): the `explore` group is used for the SQL exploration
