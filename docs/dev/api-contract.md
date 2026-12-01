# API contract

URL conventions, DTO shapes, errors, pagination and contract freshness.

---

## Routes

### DEV-API-01 — MUST: Lowercase, kebab-case, plural nouns

One router module per domain in `backend/app/api/v1/`, `APIRouter(prefix="/<domain>", tags=[...])`,
mounted under the v1 prefix in `main.py`.

```text
GET  /api/v1/scores
POST /api/v1/scores/import
GET  /api/v1/scores/{score_id}
```

### DEV-API-02 — MUST: Path parameters name the business key

`{id}` only for surrogate ids; business keys use their real name — `{score_id}`, `{job_id}`,
`{annotation_id}`.

### DEV-API-03 — MUST: Version prefix

All API routes are under `/api/v1/`. Health probes (`/healthz`, `/readyz`) and `/docs` are not.
The endpoint list in `PROJECT.md` §7 is mounted under this prefix.

### DEV-API-04 — MUST: `status_code=201` on create

## DTOs

### DEV-API-05 — MUST: Every route declares a `response_model`

A bare `dict` reaches the frontend as `unknown`. The response is the model itself, not wrapped in
an envelope. DTOs live in the route module that uses them — no `schemas/` package; a DTO shared
by two route modules is the signal to promote the concept to a service return type. Only binary
downloads have no model. Suffixes: [naming.md](naming.md#dto-suffixes-backend).

### DEV-API-07 — MUST: Enum fields are `Literal[...]` unions

`Literal["QUEUED", "RUNNING", "DONE", "FAILED"]` — never a bare `str` with a comment.

### DEV-API-08 — MUST: Primitive conventions

A `datetime` is ISO 8601 UTC ([DEV-FMT-01](formats.md)). Booleans read as flags: `is_deleted`,
`has_dots`. List-of-reference fields follow [DEV-NAME-02](naming.md).

### DEV-API-16 — MUST: Music data crosses the API in one shape

A note is always the same object, whatever produced it — OMR, numbered-notation recognition or manual
editing:

```json
{
  "id": "n_01",
  "measure_id": "m12",
  "degree": 1,
  "octave": 1,
  "duration": 0.5,
  "dots": 0,
  "accidental": null,
  "confidence": 0.93,
  "bbox": [10, 20, 30, 40]
}
```

The `id` is stable from recognition onwards ([DEV-UI-16](frontend-ui-conventions.md)) and the
`bbox` is in the coordinate system of the preprocessed image, never the original upload.

## Lists and pagination

### DEV-API-09 — MUST: Bare list, or the shared `Page[T]`

Return a bare `list[XxxOut]` when the response is just the list; an `XxxResponse` envelope only
when context fields ride along. Paged endpoints use `Page[T]` from
`backend/app/api/v1/pagination.py` — `{items, page, page_size, total}` — and its `page` /
`page_size` query params. No per-route paging shapes.

### DEV-API-15 — MUST: A paged list has a stable default order

Order by the first displayed column, ascending, with the primary key as tiebreak, so no row shows
on two pages or none. The order is in the SQL — a client-side default sort would reorder only the
current page. The score library orders by creation time descending, with the id as tiebreak.

### DEV-API-17 — MUST: Sorting is a whitelist, and the tiebreak stays

A paged list that offers sorting accepts optional `sort_by` (a field in its `XxxOut`) and
`sort_dir` (`asc` or `desc`; default `asc`). Only the fields the service whitelists are accepted —
anything else is `422 VALIDATION_ERROR`. The chosen expression is followed by the primary key in
the same direction, so a page boundary cannot repeat or drop a row. Without `sort_by` the list
keeps its DEV-API-15 order.

## Errors

### DEV-API-10 — MUST: `{"detail": <human>, "code": <MACHINE_CODE>}`

Clients branch on `code`; `detail` may be reworded freely. Global handlers in
`backend/app/main.py` render `ApiError`, `HTTPException` and validation errors.

A response may carry a third key, `details`: an object of machine-readable extras a client can
branch on, such as the measure that failed a grammar check. It is optional, and absent when there
is nothing to add. `detail` still carries the same fact in words — `details` is for the client,
never the only place the information lives.

| Status | When | Status | When |
|---|---|---|---|
| 400 | Invalid body or parameters | 409 | Conflict (duplicate score) |
| 404 | Not found | 413 | Upload larger than the limit |
| 415 | Unsupported file type | 422 | Validation error |
| 424 | Recognition failed | 500 | Unexpected server error |

Codes a client may need to tell apart from the status default (`backend/app/core/errors.py`):

| Code | Status | Meaning |
|---|---|---|
| `UNSUPPORTED_FILE` | 415 | The upload is not a PDF, PNG or JPG |
| `FILE_TOO_LARGE` | 413 | The upload exceeds the limit in settings |
| `DUPLICATE_SCORE` | 409 | The same file was already imported (same content hash) |
| `NOT_FOUND` | 404 | The score, job or annotation does not exist |
| `RECOGNITION_FAILED` | 424 | The pipeline ran and produced no usable result |
| `GRAMMAR_VIOLATION` | 422 | The submitted MusicXML fails a music-theory check |
| `UNSUPPORTED_ENGINE` | 424 | The requested OMR engine is not installed |

### DEV-API-11 — MUST NOT: Leak internals in `detail`

No ORM object, request body, file path or stack trace — `detail` ends up in the browser.

### DEV-API-12 — SHOULD: Retry-safe writes

Make retryable writes idempotent: an import of the same file twice creates one score
([DEV-JOB-04](job-pipeline.md)).

## Contract freshness

### DEV-API-13 — MUST: Re-export in the same commit as the DTO change

```bash
make export-contracts   # backend → contracts/backend/openapi.json → frontend/src/api/schema.d.ts
```

### DEV-API-14 — MUST: A seam change is its own commit

A contract change lands before the change that uses it (seam-first). An additive change the
consumer does not yet use may share one commit.
