# Storage and persistence

SQLite, the SQLAlchemy session, and schema changes.

---

## Access

### DEV-STOR-01 — MUST: One SQLite database file, under `data/`

The path comes from `SMC_DATABASE_PATH` and defaults to `data/sheet_music.db`. The file is
git-ignored. Nothing else may open a second connection to a different file.

### DEV-STOR-02 — MUST: Async all the way down

All database access is async (SQLAlchemy 2.0 + `aiosqlite`), from route handler to session.
Never call a blocking HTTP client, file parser or model inference inside an `async def` — it
stalls the event loop. CPU-bound or sync-only work (music21, OpenCV, an OMR engine) goes through
`asyncio.to_thread`.

### DEV-STOR-03 — MUST: One session per request

One `AsyncSession` per request, from the `get_db_session` dependency. Never share a session
across requests.

### DEV-STOR-04 — MUST: One write transaction per request

`get_db_session` commits when the handler returns and rolls back when it raises. Let errors
propagate — catching an exception to return normally commits a partial write.

### DEV-STOR-05 — MUST: Every outbound call has a timeout

Database, HTTP, subprocess and object-store calls take a timeout from `core.config` (default
10 s). No call may wait forever. A recognition run that exceeds the job timeout is a failure
([DEV-JOB-05](job-pipeline.md)), not a hang.

### DEV-STOR-06 — MUST: Model conventions (`backend/app/db/`)

- One class per table; `__tablename__` matches the table exactly.
- `Mapped[...]` annotations; never the legacy `Column` API.
- One `DeclarativeBase` in `db/base.py`.
- No implicit lazy loading in async code — load relationships explicitly.

Use the models for writes in services and jobs. Use model-backed SQLAlchemy statements for
conditional updates and upserts.

### DEV-STOR-07 — MUST: The models are the schema's single source of truth

Generate migrations with `make revision` (autogenerate) and review every generated revision.
`make schema-check` proves zero drift against the migrations and `create_all` equivalence.
Revision IDs are `YYYYMMDD_NNNN`; `NNNN` is a global counter, never reused.

### DEV-STOR-08 — MUST: Every revision has a working `downgrade()`

`downgrade base` leaves nothing behind and `upgrade head` succeeds again. Apply every new
revision to an empty database before committing (`make migrate` on a fresh `data/`).

### DEV-STOR-09 — MUST NOT: Edit an applied revision

Exception: while the local database can be rebuilt from a backup, revisions may be squashed —
recorded in the new revision's docstring.

### DEV-STOR-10 — MUST NOT: N+1 queries

Use joins, `selectinload` or `joinedload`. Never query once per row in a loop.

### DEV-STOR-11 — SHOULD: Index what you filter, join and sort on

### DEV-STOR-12 — MUST: Foreign keys and WAL are on

`PRAGMA foreign_keys=ON` and the WAL journal mode are set at connection setup, not per call.
SQLite allows one writer at a time: a job that writes while the UI saves must not fail with
`database is locked`.

### DEV-STOR-13 — MUST: Never delete `data/`

Backup is copying the folder. The raw OCR results and the uploaded files are never overwritten
([DEV-SEC-09](security-and-dependencies.md)). A destructive migration ships with the data
exported, never with a `DROP`.

### DEV-STOR-14 — MUST NOT: Store large binaries in the database

Uploaded PDFs, rendered pages and exported images live as files under `data/`; the database holds
their path and metadata. The database holds score data, annotations, lyrics and job records.
