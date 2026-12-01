# docs/dev — Engineering rules

Generic engineering rules for all code in this repository. Domain knowledge lives in
[`docs/project/`](../project/), which overrides these rules only through
[`overrides.md`](../project/overrides.md). The file index is in [`AGENTS.md`](../../AGENTS.md).

## Rule levels

| Level | Meaning |
|---|---|
| **MUST / MUST NOT** | Blocks the change. Deviating needs a recorded override or decision. |
| **SHOULD** | The default. Deviate only with a reason stated in the commit. |

Rule IDs (`DEV-<AREA>-NN`) are stable and never reused — see [DEV-DOC-05](doc-maintenance.md).
To change a rule, edit its file in a commit and log the change in [`docs/CHANGELOG.md`](../CHANGELOG.md).

| Area | Prefix | Covers |
|---|---|---|
| Principles | `DEV-GEN` | KISS, reuse, size of a unit |
| Workflow | `DEV-WFLOW` | The task loop and the definition of done |
| Structure | `DEV-STRUCT` | The tree and the import direction |
| Naming | `DEV-NAME` | Names, in Python and TypeScript |
| Modularity | `DEV-MOD` | File and function size, imports |
| Formats | `DEV-FMT` | Dates, numbers, music values |
| Helpers | `DEV-HELP` | Where helpers and types live |
| API | `DEV-API` | Routes, DTOs, errors, pagination |
| Storage | `DEV-STOR` | SQLite, models, migrations |
| Errors | `DEV-ERR` | Exceptions, logging |
| Config | `DEV-CFG` | Environment variables, secrets |
| Frontend | `DEV-UI` | MUI, state, the score canvas, i18n |
| Jobs | `DEV-JOB` | The background recognition pipeline |
| ML | `DEV-ML` | Training, synthetic data, model formats |
| Tests | `DEV-TEST` | Tiers, naming, coverage |
| Tooling | `DEV-TOOL` | Containers, lint, format, typecheck |
| Git | `DEV-GIT` | Branches, commits, decisions |
| Security | `DEV-SEC` | Validation, local-only exposure, dependencies |
| Docs | `DEV-DOC` | How the docs stay healthy |

## Onboarding checklist (first day)

If a step needs a question answered, that is a doc gap — fix it here.

- [ ] Read `README.md`, `AGENTS.md`, then this file.
- [ ] Docker with `docker compose` installed; `make help` runs from the repo root.
- [ ] `cp docker/.env.example docker/.env`.
- [ ] `make dev` — API on `127.0.0.1:8000`, web on `127.0.0.1:5173`; `/healthz` returns ok.
- [ ] Run the [definition of done](ai-agent-workflow.md#definition-of-done) on a clean tree — all green.
- [ ] Skim [`docs/project/domain-glossary.md`](../project/domain-glossary.md) and
      [`docs/project/music-rules.md`](../project/music-rules.md).
- [ ] Trace one page in `frontend/src/pages/` to its service in `backend/app/services/`, and one
      rule in `frontend/src/adapters/` to the note id it resolves.

## Where a rule does not apply

A rule file may carry a rule that does not apply to this project. Such a rule is **removed**, not
ignored — an unused rule is a rule nobody reads. Where a dev rule applies with a different
meaning, the change is declared in [`docs/project/overrides.md`](../project/overrides.md).
