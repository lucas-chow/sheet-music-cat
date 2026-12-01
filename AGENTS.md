# AGENTS.md

House rules for anyone changing this repository, human or agent.

**This file is a prompt, not documentation.** It is the entry point — every rule lives in
`docs/dev/` (generic) or `docs/project/` (domain-specific). Read the relevant file for the task
at hand; do not load everything.

## Precedence

`docs/project/*` **overrides** `docs/dev/*` when they conflict. Overrides must be declared in
[`docs/project/overrides.md`](docs/project/overrides.md). An undeclared override is invalid.

## Mandatory workflow

1. Read this file, then the relevant `docs/dev/` and `docs/project/` files **before the first edit** — path-scoped stubs in `.claude/rules/` remind agents, but they fire only on reads, so for a new file read the matching rule file yourself.
2. Search the codebase for existing helpers, types and components **before** writing new ones.
3. Make a small, focused change. Run the [definition of done](docs/dev/ai-agent-workflow.md#definition-of-done).
4. Update docs if a rule or domain fact changed. Fix stale docs you meet on the way.
5. State in the commit what was reused and what was created.

## The project

Sheet Music Studio: upload a printed score (PDF or image), recognise it locally with OMR/OCR,
and edit it as MusicXML — transpose, change key signatures, annotate, add lyrics, practise.

Personal use: one user, one machine, no accounts, offline by default. The specification and the
phase plan are [`PROJECT.md`](PROJECT.md); the domain rules are in
[`docs/project/`](docs/project/). The music terms have one name each in
[`domain-glossary.md`](docs/project/domain-glossary.md).

| Path | Owns |
|---|---|
| `backend/` | FastAPI application: ingest, staff OMR adapter, numbered-notation recognition, MusicXML conversion, music-theory checks, transposition, range analysis, export, background jobs |
| `frontend/` | Vite + React + TypeScript: score viewer (staff SVG + numbered notation DOM), annotation layer, correction UI, lyrics editor, player, toolbar |
| `ml_pipeline/` | Training only: synthetic data generation, model training, evaluation. Never imported by the backend at run time. |
| `contracts/` | Generated seam contracts (the OpenAPI snapshot and its TypeScript form). Never hand-edited |
| `docker/` | Container images and compose files; every runnable command goes through it |
| `models/` | Model weights (git-ignored) |
| `data/` | SQLite database and uploaded score files (git-ignored) |
| `samples/` | Test scores (git-ignored — see [DEV-SEC-15](docs/dev/security-and-dependencies.md)) |
| `tools/` | Developer scripts: score comparison, dataset preparation, model export |
| `docs/` | `dev/` engineering rules, `project/` domain knowledge, `specs/` dated specifications |

## Engineering rules — `docs/dev/`

| File | Topic |
|---|---|
| [principles](docs/dev/principles.md) | KISS, rule of three, one responsibility |
| [ai-agent-workflow](docs/dev/ai-agent-workflow.md) | Task loop, the single definition of done |
| [folder-structure](docs/dev/folder-structure.md) | Fixed repo tree, dependency direction |
| [naming](docs/dev/naming.md) | Naming conventions (Python + TypeScript) |
| [file-size-and-modularity](docs/dev/file-size-and-modularity.md) | Size limits, import rules |
| [formats](docs/dev/formats.md) | Date, time and number display rules |
| [helpers-and-types](docs/dev/helpers-and-types.md) | Helper locations, type sharing |
| [api-contract](docs/dev/api-contract.md) | URL conventions, errors, pagination |
| [storage-and-persistence](docs/dev/storage-and-persistence.md) | SQLite, models, schema changes |
| [error-handling-and-logging](docs/dev/error-handling-and-logging.md) | Exceptions, log levels |
| [config-and-secrets](docs/dev/config-and-secrets.md) | Env vars, secrets policy |
| [frontend-ui-conventions](docs/dev/frontend-ui-conventions.md) | MUI, API client, state, i18n, the score canvas |
| [job-pipeline](docs/dev/job-pipeline.md) | Background recognition jobs |
| [ml-pipeline](docs/dev/ml-pipeline.md) | Training, synthetic data, model formats |
| [testing](docs/dev/testing.md) | Test tiers, naming, coverage |
| [tooling-and-ci](docs/dev/tooling-and-ci.md) | Containers, lint, format, typecheck commands |
| [git-and-collaboration](docs/dev/git-and-collaboration.md) | Branches, commits, review |
| [security-and-dependencies](docs/dev/security-and-dependencies.md) | Validation, local-only exposure, dependencies |
| [doc-maintenance](docs/dev/doc-maintenance.md) | How docs stay healthy |

## Domain knowledge — `docs/project/`

| File | Contents |
|---|---|
| [domain-glossary](docs/project/domain-glossary.md) | Canonical music terms and their code identifiers |
| [music-rules](docs/project/music-rules.md) | Numbered domain rules (`PRJ-MUS-*`) |
| [decisions](docs/project/decisions.md) | Recorded decisions (ADR) |
| [open-decisions](docs/project/open-decisions.md) | Awaiting a human call |
| [overrides](docs/project/overrides.md) | Which dev rules this project overrides, and why |

Specifications: [docs/specs/](docs/specs/). The live plan: [`PROJECT.md`](PROJECT.md).
The numbered-notation text format: [docs/numbered-dsl.md](docs/numbered-dsl.md).
The OMR engine comparison: [docs/omr-evaluation.md](docs/omr-evaluation.md).
The pinned dependencies, their licences and their maintenance status:
[docs/dependencies.md](docs/dependencies.md).
