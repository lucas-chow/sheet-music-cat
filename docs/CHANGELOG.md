# Changelog

Every created, changed, merged, split or retired rule or doc file gets a row here
([DEV-DOC-06](dev/doc-maintenance.md)). Newest first.

| Date | File | Action | Reason |
|---|---|---|---|
| 2026-12-03 | `docs/dev/frontend-ui-conventions.md` | changed | `DEV-UI-21` — a freehand mark is anchored to the note it was drawn on, like every other annotation |
| 2026-12-03 | `PROJECT.md` | changed | §9's tree: the pages each sit in their own folder, and the components folder holds only the shared chrome |
| 2026-12-03 | `docs/dev/folder-structure.md` | changed | The tree carries the page folders |
| 2026-12-03 | `docs/dev/testing.md` | changed | `DEV-TEST-17` — the end-to-end suite and how `make check` runs it; the suite has a stack of its own, so it never touches the developer's `data/` |
| 2026-12-03 | `docs/dev/folder-structure.md` | changed | The tree carries the end-to-end suite and the frontend's contexts |
| 2026-12-03 | `docs/dev/frontend-ui-conventions.md` | changed | `DEV-UI-20` — the icon set is Font Awesome, drawn through MUI's `SvgIcon` |
| 2026-12-03 | `docs/dependencies.md` | changed | The Font Awesome icon set, Playwright and axe-core join the pinned dependencies |
| 2026-12-01 | `docs/dependencies.md` | created | Every pinned dependency with its licence and maintenance status — the check `PROJECT.md` §8 asks for in Phase 0 |
| 2026-12-01 | `docs/dev/git-and-collaboration.md` | changed | `DEV-GIT-02` now names `develop` as the integration branch; `main` holds what is released |
| 2026-12-01 | `docs/dev/formats.md` | changed | `DEV-FMT-08` counts durations in quarter notes, the unit `PROJECT.md` §5.2 uses |
| 2026-12-01 | `docs/numbered-dsl.md` | changed | The text format is specified now, with the symbols it uses and the ones it does not |
| 2026-12-01 | `PROJECT.md` | changed | §7 carries the version prefix, §8 the containers and the package manager, §9 the tree that the code now matches |
| 2026-12-01 | `docs/project/decisions.md` | changed | Decisions 15–17: the closest-key transposition, the duration unit, and the missing models |
| 2026-12-01 | `docs/numbered-dsl.md` | created | Placeholder for the numbered-notation DSL, with the questions the specification has to settle |
| 2026-12-01 | `docs/omr-evaluation.md` | created | Placeholder for the engine bake-off, with what it has to measure |
| 2026-12-01 | `docs/CHANGELOG.md` | created | This file |
| 2026-12-01 | `docs/specs/` | created | Placeholder for dated design specifications |
| 2026-12-01 | `AGENTS.md` | created | The agent entry point; names the rule file for the task at hand |
| 2026-12-01 | `CLAUDE.md` | created | `@AGENTS.md` — one entry point for every agent |
| 2026-12-01 | `docs/dev/*` | created | The engineering rule set, ported from FEHD-IDAI's `docs/dev` and rewritten for this stack |
| 2026-12-01 | `docs/dev/README.md` | created | Rule levels, the ID namespace, the onboarding checklist |
| 2026-12-01 | `docs/dev/principles.md` | created | `DEV-GEN-01` … `DEV-GEN-08`, ported unchanged |
| 2026-12-01 | `docs/dev/ai-agent-workflow.md` | created | `DEV-WFLOW-01` … `DEV-WFLOW-06`; the definition of done now runs through `make` |
| 2026-12-01 | `docs/dev/folder-structure.md` | created | `DEV-STRUCT-01` … `DEV-STRUCT-06`; the tree is this project's, and `ml_pipeline/` may not be imported by the backend |
| 2026-12-01 | `docs/dev/naming.md` | created | `DEV-NAME-01` … `DEV-NAME-05`; added the music-term rules `DEV-NAME-03` and `DEV-NAME-04` |
| 2026-12-01 | `docs/dev/file-size-and-modularity.md` | created | `DEV-MOD-01` … `DEV-MOD-08`; added `DEV-MOD-07` (a module mixes no notations) |
| 2026-12-01 | `docs/dev/formats.md` | created | `DEV-FMT-01` … `DEV-FMT-07`; added `DEV-FMT-08` … `DEV-FMT-10` for durations, tempo and semitone offsets |
| 2026-12-01 | `docs/dev/helpers-and-types.md` | created | `DEV-HELP-01` … `DEV-HELP-05`; added `DEV-HELP-02` (music-theory helpers live in `core`) |
| 2026-12-01 | `docs/dev/api-contract.md` | created | `DEV-API-01` … `DEV-API-17`; added the note shape (`DEV-API-16`) and the sorting rule (`DEV-API-17`) |
| 2026-12-01 | `docs/dev/storage-and-persistence.md` | created | `DEV-STOR-01` … `DEV-STOR-14`; replaces the ported `DEV-DB-*` set, which was PostgreSQL-specific |
| 2026-12-01 | `docs/dev/error-handling-and-logging.md` | created | `DEV-ERR-01` … `DEV-ERR-08`; added `DEV-ERR-04` (a failed recognition is a typed error) |
| 2026-12-01 | `docs/dev/config-and-secrets.md` | created | `DEV-CFG-01` … `DEV-CFG-09`; `SMC_` prefix, an optional feature stays off, a model is found by name |
| 2026-12-01 | `docs/dev/frontend-ui-conventions.md` | created | `DEV-UI-01` … `DEV-UI-19`; MUI kept, the score canvas and the note-ID anchor added, i18n adjusted for Chinese score data |
| 2026-12-01 | `docs/dev/job-pipeline.md` | created | `DEV-JOB-01` … `DEV-JOB-10`; replaces the ported `DEV-WRK-*` cron set |
| 2026-12-01 | `docs/dev/ml-pipeline.md` | created | `DEV-ML-01` … `DEV-ML-10`; new area, no counterpart in the ported set |
| 2026-12-01 | `docs/dev/testing.md` | created | `DEV-TEST-01` … `DEV-TEST-16`; the PostGIS tiers became temporary-database and model tiers |
| 2026-12-01 | `docs/dev/tooling-and-ci.md` | created | `DEV-TOOL-01` … `DEV-TOOL-16`; Docker-first, `linux/arm64`, no remote CI |
| 2026-12-01 | `docs/dev/git-and-collaboration.md` | created | `DEV-GIT-01` … `DEV-GIT-12`; review tiers decide the care, not a number of reviewers |
| 2026-12-01 | `docs/dev/security-and-dependencies.md` | created | `DEV-SEC-01` … `DEV-SEC-14`; the authorisation set is replaced by the local-exposure set |
| 2026-12-01 | `docs/dev/doc-maintenance.md` | created | `DEV-DOC-01` … `DEV-DOC-08`, ported unchanged |
| 2026-12-01 | `docs/project/domain-glossary.md` | created | One name per music term, with its code identifier |
| 2026-12-01 | `docs/project/music-rules.md` | created | `PRJ-MUS-01` … `PRJ-MUS-14` |
| 2026-12-01 | `docs/project/decisions.md` | created | Decisions 1–14, including the three taken while porting the rules |
| 2026-12-01 | `docs/project/open-decisions.md` | created | The two questions from `PROJECT.md` §12 plus five new ones |
| 2026-12-01 | `docs/project/overrides.md` | created | The active overrides and the list of retired ported rule IDs |
| 2026-12-01 | `docs/README.md` | created | The docs index |
