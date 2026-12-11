---
type: adr
number: "0001"
status: accepted
date: 2026-12-11
supersedes:
superseded_by:
---

# 0001 — Ingest Sirene from the monthly stock files rather than the API

## Context

FirmGraph needs the whole Sirene register, not individual companies: tens of millions of legal units and establishments (exact volumes measured during the v0.1 profiling), refreshed every month.

INSEE offers two ways to get this data:
- the **Sirene API**, designed to look up one company, or a small filtered set, at a time, with a request quota and cursor-based pagination;
- the **monthly stock files**, published in Parquet on data.gouv.fr.

The pipeline is analytical: it joins, counts and groups millions of rows, which is not what a transactional, row-by-row interface is built for. It must also be reproducible: the risk model (module 2) needs the state of a company at a past date.

## Decision

Ingest Sirene from the monthly stock files (legal units and establishments, in Parquet). Each month's files are archived as a dated snapshot in `raw/sirene/<table>/snapshot_month=YYYY-MM/`, after the personal-data filter described in [ADR 0002](0002-rgpd-filtering-at-ingestion.md).

## Alternatives considered

- **Full extraction through the Sirene API**: rejected. Paging through the whole register under the request quota would take a very long time, and every interruption, quota error and retry would have to be handled. The API is built for transactional lookups, not bulk analytics.
- **Monthly stock plus the API for daily updates (hybrid)**: not needed for v1.0. A possible evolution later, if data fresher than one month becomes necessary.

## Consequences

- \+ One download per month instead of tens of thousands of requests: a simpler and more robust ingestion.
- \+ Dated, immutable snapshots: the pipeline can be replayed on any month, and two months can be compared to build the company history (SCD2, v0.7).
- \+ Parquet is columnar: Athena only reads the columns a query uses, which keeps costs low.
- − The data is up to one month old: changes between two stocks (closures, transfers) appear late.
- − The files weigh several gigabytes: the download and filter run outside Lambda (GitHub Actions, v0.3) and must stream the data rather than load it all in memory.
- − A new snapshot is added to S3 every month: storage to monitor.

## References

- [ADR 0002](0002-rgpd-filtering-at-ingestion.md): personal-data filtering at ingestion
- Roadmap, v0.3: monthly Sirene ingestion
