# Folder structure

The fixed repository tree and the direction imports may flow.

---

## Repository layout

```text
Makefile                         # every dev command; wraps docker/
AGENTS.md                        # the agent entry point
PROJECT.md                       # the specification and the phase plan
pyproject.toml                   # Python dependencies for backend + ml_pipeline (uv)
uv.lock                          # committed lock file
contracts/                       # seam contracts (generated, never hand-edited)
  backend/openapi.json           # snapshot of the live FastAPI spec
docker/                          # container images and compose files
  Dockerfile.backend
  Dockerfile.frontend
  compose.yaml
  nginx/security-headers.conf
docs/
  dev/                           # generic engineering rules (this directory)
  project/                       # domain knowledge and project-specific rules
  specs/                         # dated design specifications
  numbered-dsl.md                  # the numbered-notation text format
  omr-evaluation.md              # the OMR engine comparison
frontend/
  package.json
  pnpm-lock.yaml
  playwright.config.ts           # the end-to-end suite's configuration
  e2e/                          # the end-to-end suite, in a browser
  src/
    api/                         # generated schema.d.ts — never hand-edited
    adapters/                    # dual-view coordinate adapter (note ID → screen position)
    components/                  # reusable UI components and chrome
    contexts/                    # React contexts (the language, the score, the view mode)
    pages/                       # route pages and their page-specific parts
      library/                   # the score library
      score/                     # the score page: the score, the player, the tools
    services/                    # the API client
    store/                       # score state
    types/                       # shared TypeScript types
    utils/                       # pure utility functions
backend/
  app/
    main.py                      # FastAPI app factory
    api/v1/                      # HTTP routers + their DTOs
    services/                    # orchestration and business rules
    clients/                     # one module per external system (OMR engines, LLM)
    core/                        # settings, logging, errors, pure helpers
    db/                          # SQLAlchemy models, session management
    ingest/                      # PDF → image, preprocessing, multi-page merge
    omr_staff/                   # staff engine adapter
    omr_numbered/                  # numbered-notation recognition and geometric assembly
    convert/                     # numbered notation ↔ MusicXML, MusicXML / MIDI import
    grammar/                     # music21 music-theory checks
    transpose/                   # transposition
    range/                       # range analysis
    export/                      # MusicXML / PDF / MIDI / PNG export
    jobs/                        # background recognition jobs
  migrations/                    # Alembic revisions
  tests/                         # flat: test_<module>.py
ml_pipeline/                      # training only, never part of the serving runtime
  synth_data/                    # LilyPond + numbered-notation generator synthetic data
  train/                         # model training scripts
  evaluate/                      # accuracy reports
models/                           # model weights (git-ignored)
data/                             # SQLite database and score files (git-ignored)
samples/                          # test scores (git-ignored)
tools/
  musicxml_diff.py               # compare recognition results against ground truth
```

### DEV-STRUCT-05 — MUST NOT: Add a top-level folder without updating this tree

The tree above and `PROJECT.md` §9 must agree. Update both in the same change.

## Dependency direction

### DEV-STRUCT-01 — MUST: Layers import only downward

```text
backend:  api/v1/  →  services/  →  clients/  →  core/ + db/
          api/v1/  →  jobs/
```

| Layer | Owns | Never |
|---|---|---|
| `api/v1/` | Validation, status codes, response shape | Business logic |
| `services/` | Orchestration, business rules | Importing `app.api` or knowing HTTP |
| `clients/` | Transport, retries, parsing for one external system | Business rules |
| `core/`, `db/` | Settings, logging, engine, pure helpers | Importing `services/` |

### DEV-STRUCT-02 — MUST NOT: Circular imports

If two modules need each other, move the shared code one layer down.

### DEV-STRUCT-03 — MUST: Models live only in `backend/app/db`

The SQLAlchemy models and the Alembic migrations live in `backend/app/db` and `backend/migrations`.
No other module declares a table. `backend/app` imports them from source, not as an installed
wheel.

### DEV-STRUCT-04 — MUST: Frontend is organised by page

A page lives in `pages/<domain>/`, with its page-specific parts beside it
([DEV-UI-04](frontend-ui-conventions.md)). Only code used by two or more pages moves to
`components/`, `utils/` or `types/`.

### DEV-STRUCT-06 — MUST: `ml_pipeline/` is never imported by the backend

Training code depends on heavy, GPU-oriented libraries and may not exist on the inference
machine. The backend loads a trained artefact from `models/` and never imports from
`ml_pipeline/`. A shared helper is copied into `backend/app/core/`, not imported across the
boundary ([DEV-ML-01](ml-pipeline.md)).
