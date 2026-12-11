---
type: adr
number: "0002"
status: accepted
date: 2026-12-11
supersedes:
superseded_by:
---

# 0002 — Filter personal data at ingestion, before anything reaches `raw/`

## Context

FirmGraph only covers diffusible legal entities: no natural person may appear in the data lake or in the graph (RGPD). The sources, however, do contain personal data:
- **Sirene** lists sole proprietors (*entrepreneurs individuels*, legal category `1000`: micro-entrepreneurs, doctors, craftspeople…) with their name, first names, sex and often a home address. Units whose owner restricted publication have a partial diffusion status (`statutDiffusionUniteLegale = 'P'`).
- **BODACC** announcements can name sole proprietors and company managers.
- **Wikidata** items with a SIREN are normally organisations, but nothing prevents a person from carrying one.

Being open data does not take this data out of the RGPD: reusing it would make the project responsible for that processing, bound by purpose limitation, minimisation, accuracy and limited retention.

At the same time, `raw/` is append-only and Sirene snapshots are kept every month. Personal data written there could never be removed, for example when a sole proprietor later restricts the publication of their data.

## Decision

Remove personal data **during ingestion, before anything is written to S3**:
- **Sirene**: keep only legal entities (legal category other than `1000`) with full diffusion (`'O'`), drop the personal-data columns, and keep only the establishments of the units kept.
- **BODACC**: keep only announcements about legal entities, and only the structured fields listed in the data contract; drop every field that names a natural person.
- **Wikidata**: exclude items that are humans.
- **The graph** does not model ultimate beneficial owners (UBOs), who are natural persons.

dbt tests (v0.6) check again, downstream, that no sole proprietor and no personal-data column remains.

## Alternatives considered

- **Filter in dbt staging** (the initial roadmap plan): rejected. `raw/` would hold personal data indefinitely, so either the immutability of `raw/` or the RGPD would have to give way.
- **Keep the full data in `raw/` behind access restrictions**: rejected. It is still processing personal data without need (minimisation), and every monthly snapshot would have to be purged on request.
- **Include UBOs in the graph**: rejected, although they are central to KYB. They are natural persons, and public access to the beneficial ownership register has been restricted since a 2022 ruling of the Court of Justice of the EU.

## Consequences

- \+ No personal data is ever stored: no data-subject requests to handle, and `raw/` can stay immutable.
- \+ RGPD by design, enforced by tests at two levels: a strong point to explain in a bank interview.
- − `raw/` is no longer an exact copy of the source. Bringing sole proprietors in later would mean downloading the stocks again, and older stocks may no longer be available.
- − Sole proprietors are a large share of French companies and of business failures: the failure statistics (business question 3) cover legal entities only, and the documentation must say so.
- − The filter becomes critical code: it needs its own tests and a check before upload (v0.3).

## References

- [ADR 0001](0001-sirene-monthly-stock-files.md): Sirene ingested from the monthly stock files
- Roadmap, v0.3 (Sirene filter), v0.4 (BODACC minimisation), v0.6 (dbt RGPD tests)
- `docs/rgpd.md` (to be written)
