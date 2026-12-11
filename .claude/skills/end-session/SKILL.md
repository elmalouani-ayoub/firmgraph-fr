---
name: end-session
description: End-of-session cleanup for FirmGraph. Cleans, formats and enriches the ADRs, today's Obsidian journal note, LEARNING_LOG.md and CHANGELOG.md, syncs the ADRs from the repo to the vault, and reports what changed. Never commits.
disable-model-invocation: true
---

# End of session

Clean up and format what was produced during today's session. Follow the rules in `CLAUDE.md` and in the vault's `Accueil.md`; they win over anything here.

The vault is the folder listed under `permissions.additionalDirectories` in `.claude/settings.local.json`. Below, "the vault" means that folder.

## Hard limits

- Never commit, push, or write a commit message.
- Never read or display `data/`. Never touch the vault's `.obsidian/`.
- Never rename, move or delete a vault note: suggest it in the report instead. Files in the repo may be renamed with `git mv` (or `mv` if untracked).
- Never invent content: no learning I did not write, no decision I did not take. Enrichment means making what I wrote precise, sourced and linked.
- Keep my voice and the language I wrote in (English or French), except for ADRs, which are always in English.
- Do not touch the "Définition" section of concept notes in `03 Concepts/`.

## 1. Gather the session

1. Today's date.
2. In the repo: `git status`, `git diff --stat`, and `git log --since=midnight --stat`.
3. In the vault: the notes modified today (outside `.obsidian/`).
4. What was done in this conversation, if any.

Use this to know which files belong to the session. Only clean those, plus the files the steps below always check.

## 2. ADRs (`docs/adr/`)

For each ADR created or modified today, and for any file in `docs/adr/` that does not follow the conventions:

1. **Name**: `NNNN-short-title.md` (lowercase, hyphens, English), numbered with the next free number in writing order. Never reuse a number.
2. **Structure**: the frontmatter and sections of `docs/adr/template.md`. Status values: `proposed`, `accepted`, `superseded`, `rejected`. If the status is unclear from my text, use `proposed` and say so in the report.
3. **Language**: correct English, clear and concise. Fix spelling, grammar and dates (ISO format `YYYY-MM-DD`; flag impossible dates).
4. **Enrich**, without changing the decision:
   - Context: the constraints and facts that make the problem real, taken from the roadmap, the vision note, `docs/data-contracts.md` or the conversation.
   - Alternatives considered: each option I mentioned or implied, with why it was rejected.
   - Consequences: both the gains (+) and the costs or risks (−).
   - References: related ADRs and roadmap versions, as relative Markdown links (no `[[wikilinks]]`: GitHub does not render them).
   - Do not state facts you are unsure of; phrase them carefully or leave them out.
5. **Accepted ADRs committed before today**: do not change their content. Only `status` and `superseded_by` may change, when a new ADR supersedes them.

Then **sync to the vault**, one way only:
- Copy every ADR from `docs/adr/` (not `template.md`) unchanged into the vault's `02 Projet/ADR/`, overwriting older copies.
- If a vault copy differs from the repo version and was edited in Obsidian, do not overwrite it: report the difference and ask.
- Update `02 Projet/ADR/registre-des-decisions.md`: one row per ADR (number, wikilink with a French label, status, roadmap version); remove the "à écrire" row an ADR replaces.

## 3. Today's journal note (vault `01 Journal/YYYY/YYYY-MM-DD.md`)

If today's note does not exist, do not create it: say so in the report and offer to create it from `90 Modeles/modele-journal.md`.

If it exists:
1. **Structure**: frontmatter (`type: journal`, `date`) and the sections of `90 Modeles/modele-journal.md`: To Dos, Main takeaways, Questions. Keep any extra section I added.
2. **Language**: fix spelling, grammar and punctuation; turn loose sentences into clear bullet points. Keep my wording where it is already clear.
3. **To Dos**: fix obvious typos (wrong version numbers, for example), and add as checked items the work actually done in the session (from git and the conversation). Do not tick items I left unticked.
4. **Main takeaways**: make each takeaway precise and correct. If one is factually wrong, correct it and list the correction in the report. Add the key facts established during the session that support what I wrote.
5. **Links**: add `[[wikilinks]]` to existing notes (match file names and `aliases` in `03 Concepts/`, `02 Projet/`, `04 Documentation/` and the ADR copies). For a concept with no note yet, a link to a lowercase, hyphenated, accent-free name is fine: it shows as a grey node, a concept still to write. List those in the report.
6. **Questions**: add the open questions that came up in the session and were not answered.
7. Add today's note at the top of "Journal récent" in `Accueil.md` if it is missing.

Never edit the journal notes of previous days.

## 4. `LEARNING_LOG.md` (repo)

- Make sure there is an entry for today, in the format of the existing entries: a `## YYYY-MM-DD` heading and three bullets, **Learned**, **Not understood**, **To review**.
- If today's entry is missing, draft it from the journal note and mark it in the report as a draft for me to check.
- Fix the language and any factual error (listed in the report). Leave "—" where I wrote nothing.

## 5. `CHANGELOG.md` (repo)

- Keep the Keep a Changelog format: a short header, then an `## [Unreleased]` section with `Added`, `Changed`, `Fixed`, `Removed` subsections as needed.
- Add one line per notable change of the session (new files, docs, ADRs, infrastructure, pipeline code). Skip pure formatting changes.

## 6. Checks (report only, do not fix)

- Vault notes created or modified today that break the naming rule (lowercase, hyphens, no accents), lack a `type` property, or are linked from no other note.
- Inconsistencies between the roadmap, `README.md`, `CLAUDE.md` and the vault introduced during the session.
- Roadmap tasks completed in the session but not ticked in `02 Projet/firmgraph-roadmap-v1.md`: list them, and tick them only if the work is clearly done.

## 7. Report

End with a short report:
1. **Changed**: each file, with one line on what changed.
2. **Corrections**: factual errors corrected in my notes, with the right version.
3. **To decide**: anything you were unsure about (ADR status, conflicting copies, renames to do in Obsidian, a missing journal note).
4. **Suggested next session**: the next unticked roadmap tasks.
5. **Commit scope**: the repo files to stage for the session commit. Do not write the commit message.
