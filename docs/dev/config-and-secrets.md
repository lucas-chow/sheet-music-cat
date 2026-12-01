# Config and secrets

Environment variables, the config module, and the secrets policy.

---

## Configuration

### DEV-CFG-01 — MUST: `SMC_` prefix

Every backend environment variable starts with `SMC_`: `SMC_DATABASE_PATH`,
`SMC_VISION_LLM_BASE_URL`.

### DEV-CFG-02 — MUST: One config module per app

Only the config module reads the environment; everything else imports it.

| App | Module |
|---|---|
| Backend | `backend/app/core/config.py` (pydantic-settings) |
| Frontend | `VITE_*` settings read only in `frontend/src/services/`; Vite's built-in `DEV` / `BASE_URL` anywhere |

### DEV-CFG-03 — MUST: Document every variable in `docker/.env.example`

With a safe example value. Developers copy it to `docker/.env`.

### DEV-CFG-04 — MUST NOT: Commit secrets

No passwords, API keys, tokens or certificates in the repository. Secrets live only in the
host-local, git-ignored `docker/.env`.

### DEV-CFG-05 — MUST: Per-environment settings are committed files

Non-secret settings live in `docker/env/<env>/<service>.env`. Never secrets.

### DEV-CFG-06 — MUST NOT: Bake environment values into images

No environment-specific values in Dockerfiles or builds. Config arrives as env vars at runtime.
Model weights, sample scores and the database are mounted volumes, never copied into an image
([DEV-TOOL-12](tooling-and-ci.md)).

### DEV-CFG-07 — MUST: Fail on missing required config

The app refuses to start without a required setting. No silent defaults for the database path or
the model directory.

### DEV-CFG-08 — MUST: An optional feature stays off by default

The Vision LLM fallback is opt-in. With no key configured, the setting is off and the pipeline
never reaches for it ([DEV-SEC-12](security-and-dependencies.md)). A required setting and an
optional one are different fields with different defaults — an optional one has no default that
implies it is on.

### DEV-CFG-09 — MUST: A model is found by name, never by absolute path

`SMC_MODEL_DIR` is the root; the code looks up `SMC_MODEL_DIR / <model-name>` and reports a
clear error when the artefact is missing. A path from the developer's machine never appears in
the source, the config or a container mount.
