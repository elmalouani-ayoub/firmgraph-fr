---
type: adr
number: "0004"
status: accepted
date: 2026-12-12
supersedes:
superseded_by:
---

# 0004 — Explore the sources in SQL files, with notebooks for visualisation only

## Context

Version 0.1 profiles the three sources (Sirene, BODACC, Wikidata) before any infrastructure is built: volumes, columns, share of legal entities, personal-data fields, data quality. The results feed the data contracts and [ADR 0002](0002-rgpd-filtering-at-ingestion.md).

The Sirene files hold tens of millions of rows, and some of them describe natural persons (sole proprietors). The repository is public: no data row may ever be committed.

There are two usual ways to explore data:
- **SQL files** run with a query engine: clean, modular, versioned like code, but the results are not kept next to the queries;
- **notebooks**: results, tables and charts right under each query, but stored as JSON (noisy diffs), with outputs saved inside the file, and cells that can be run out of order.

The project also uses SQL everywhere downstream: Athena (v0.3), dbt models (v0.6). Practising SQL now is part of the goal.

## Decision

Explore in **SQL first**:
- each question is a `.sql` file, grouped by source: `exploration/<source>/NN_topic.sql` (for example `exploration/sirene/01_volumes.sql`);
- queries run with **DuckDB** directly on the Parquet and JSON files in `data/` (gitignored), always aggregating, filtering or limiting before a result is brought into Python;
- **one notebook per source**, used only to run these SQL files and visualise their results (tables, charts), not to hold the queries;
- notebook outputs are stripped before every commit by the nbstripout pre-commit hook; only queries and aggregated results (counts, shares) are committed, and the figures that matter are copied into `docs/data-contracts.md`.

## Alternatives considered

- **Notebooks only**: rejected. Queries buried in JSON cells are hard to review and to reuse, and outputs can carry data rows into the repository.
- **SQL files only**: rejected as the only tool. Reading distributions and spotting anomalies is much easier with a chart than in a terminal.
- **SQLAlchemy in the notebooks**: rejected. DuckDB runs SQL directly on the files, with no server or connection to manage. SQLAlchemy would add a layer that brings results back row by row (slower on millions of rows), and its ORM is a way of *not* writing SQL, the opposite of the goal.
- **pandas for the exploration**: rejected. Loading the full establishments file in pandas does not fit in memory, which is the point of the v0.1 "break it on purpose" exercise.

## Consequences

- \+ SQL practice on real data, in clean, modular files with readable diffs.
- \+ The queries are close to what Athena (v0.3) and the dbt models (v0.6) will need, and can be reused.
- \+ A `.sql` file contains no results, so it cannot leak data.
- − Two places per source (the SQL files and the notebook); the notebook must read the files rather than copy the queries.
- − DuckDB's SQL dialect has shortcuts that Athena does not support (`SELECT * EXCLUDE`, `FROM`-first queries): queries meant for reuse must stay portable.
- − Notebooks still hold data in their outputs on my PC: the nbstripout hook must stay in `.pre-commit-config.yaml`, and `pre-commit install` must be run in every clone.

## References

- [ADR 0002](0002-rgpd-filtering-at-ingestion.md): personal-data fields identified during the exploration
- [ADR 0003](0003-python-environment-uv-workspace.md): DuckDB, pandas and Jupyter live in the `explore` dependency group
- Roadmap, v0.1 (exploration workspace, Sirene, BODACC, Wikidata)
