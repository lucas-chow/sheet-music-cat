# Tooling and CI

Toolchains, containers, linters and the tech baseline. The commands to run before a commit are
the [definition of done](ai-agent-workflow.md#definition-of-done).

---

## Workflow

### DEV-TOOL-01 — MUST: Everything runs in a container; `make` is the only entry point

The backend, the frontend and the tests run in the images in `docker/`. A host Python or Node
install drifts from the image and has caused silent failures. `make check`, `make test` and
`make frontend-check` are the supported commands; the `uv` and `pnpm` calls they wrap are for
debugging inside a running container.

### DEV-TOOL-02 — MUST: uv with a committed lock file

After changing a dependency run `make lock-python`. `uv.lock` is committed; `pyproject.toml`
carries the declared ranges.

### DEV-TOOL-03 — MUST: ruff for lint and format

py312, line length 100, `select = ["B","E","F","I","UP"]`, double quotes. Change the rule set
only in a dedicated change with a before/after violation count.

### DEV-TOOL-04 — MUST: Pin dependencies

Python: exact `==` pins, never `>=` or `~=`. Frontend: `^` ranges, held by the committed
`pnpm-lock.yaml`.

### DEV-TOOL-05 — MUST: Google-style docstrings

For everything new; convert on touch. No reST.

### DEV-TOOL-06 — MUST: pnpm only

The version is pinned in `package.json`. Never `npm install` or `yarn`. Never hand-edit
`pnpm-lock.yaml`.

### DEV-TOOL-07 — MUST: oxlint; no Prettier

Add a lint rule only after its false-positive cost has shown up in a commit. Formatting is
deliberately ungoverned — reformatting churn wastes review attention.

### DEV-TOOL-08 — MUST: Strict TypeScript

`strict`, `noUnusedLocals`, `noUnusedParameters`, `erasableSyntaxOnly` — constructs with runtime
output (`enum`, `namespace`, parameter properties) are illegal.

## Containers

### DEV-TOOL-09 — MUST: One image per app

`docker/Dockerfile.backend` builds the API and the job runner; `docker/Dockerfile.frontend`
builds the Vite bundle and serves it. `docker/compose.yaml` is the dev environment: it brings up
the API and the web server, mounts `data/` and `models/`, and links them.

### DEV-TOOL-10 — MUST: Published ports bind to `127.0.0.1`

```yaml
ports:
  - "127.0.0.1:8000:8000"
```

Never `8000:8000` — that publishes on every interface and turns a personal tool into a network
service ([DEV-SEC-05](security-and-dependencies.md)).

### DEV-TOOL-11 — MUST: The images target `linux/arm64`

Both machines are ARM64: the Mac mini (M6) and the DGX Spark. One image set runs on both, so
the build must not be amd64-only, and a dependency without an ARM64 wheel is a blocker, not a
warning.

### DEV-TOOL-12 — MUST: The image carries code, not data

Model weights, sample scores, the database and uploads are mounted volumes. Nothing under
`models/`, `samples/` or `data/` is copied into an image
([DEV-CFG-06](config-and-secrets.md)).

### DEV-TOOL-13 — MUST: The image runs as a non-root user

The API and the web server start as an unprivileged user. The volume mounts are writable by that
user alone.

### DEV-TOOL-14 — MUST: No remote CI

This project has no CI/CD: the definition of done runs on the developer's machine
([PROJECT.md](../../PROJECT.md) appendix). A change that would need CI to be verified — a lock file
regenerated on another platform, a dependency needing a native build — is verified locally and
recorded in [`decisions.md`](../project/decisions.md).

## Repository

### DEV-TOOL-15 — MUST: LF everywhere

`.gitattributes` has `* text=auto eol=lf`. No per-path EOL pins; exceptions go in a dedicated
change. After editing `.gitattributes`, commit `git add --renormalize .` separately.

### DEV-TOOL-16 — MUST: The contract export runs from the running app

`make export-contracts` starts the API from its image, fetches `/openapi.json` and writes
`contracts/backend/openapi.json`, then regenerates `frontend/src/api/schema.d.ts`. The export is
a build artefact, never a hand-edited file ([DEV-API-13](api-contract.md)).

## Tech baseline

Update this table in the same change that bumps any of these.

| Layer | Tool | Version | Notes |
|---|---|---|---|
| Backend language | Python | 3.12 | Native 3.12 type-hint syntax |
| Backend framework | FastAPI | 0.115.x | |
| Backend ORM | SQLAlchemy + aiosqlite | 2.0.x | async |
| Backend theory | music21 | 9.x | Grammar checks, transposition, chords |
| Backend images | OpenCV + PyMuPDF | | Preprocessing, PDF rendering |
| Backend OCR | PaddleOCR | | Lyrics and titles |
| Backend lint / test | Ruff / pytest | | |
| DB migrations | Alembic | 1.16.x | |
| Frontend build / lang | Vite / TypeScript | 8.x / ~6.0.x | |
| Frontend UI | React / MUI + Emotion | 19.x / 9.x | |
| Frontend score | Verovio (WASM) | | Staff SVG with stable note ids |
| Frontend playback | Tone.js | | MIDI playback |
| Frontend lint / pkg | oxlint / pnpm | 1.79.x / 10.x | |
| Frontend test | Vitest + RTL | | |
| Container base | `python:3.12-slim`, `node:22-slim` | | `linux/arm64` |
