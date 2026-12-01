# Helpers and types

Where helpers and types live, and how API types cross from Python to TypeScript.

---

## Helpers

### DEV-HELP-01 — MUST: Helpers are pure functions in designated places

No side effects, database access, HTTP calls or business logic. Search before adding one
([DEV-GEN-02](principles.md)).

| Location | Scope | Example |
|---|---|---|
| `backend/app/core/` | Backend-wide | `pitch.py`, `key_signature.py` |
| `frontend/src/utils/` | Frontend-wide | `format.ts`, `localized.ts` |
| Page- or component-level `utils.ts` | Local | `components/ScoreCanvas/utils.ts` |

### DEV-HELP-02 — MUST: Music-theory helpers live in `core`, not in a caller

Pitch spelling, key-signature maths and duration arithmetic are shared by the grammar checker,
the transposer and the range analyser. They live once in `backend/app/core/` and are imported by
all three. A second implementation of "which pitch is this degree in this key" is a bug, not a
variation.

### DEV-HELP-03 — MUST: Types live in designated places

| Context | Location |
|---|---|
| Backend DTOs | The route module in `backend/app/api/v1/` that uses them ([DEV-API-05](api-contract.md)) |
| Backend persistence | The SQLAlchemy models in `backend/app/db/` |
| Backend domain types | `backend/app/core/types.py` — shared dataclasses and enums |
| Frontend API types | `frontend/src/api/schema.d.ts` — generated, never hand-edited |
| Frontend shared types | `frontend/src/types/` |

### DEV-HELP-04 — MUST: The OpenAPI spec is the single source of API types

FastAPI's OpenAPI spec → `contracts/backend/openapi.json` → `schema.d.ts`. Regenerate on every
DTO change ([DEV-API-13](api-contract.md)).

### DEV-HELP-05 — MUST NOT: Hand-write API types on the consuming side

Never write a TypeScript type that mirrors a backend DTO. If the backend lacks a field you need,
record it in `contracts/backend/expectations/` and add it to the backend.
