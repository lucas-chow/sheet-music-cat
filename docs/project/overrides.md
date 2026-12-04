# Overrides

Dev rule overrides. A rule in `docs/dev/` is overridden only when listed here. An override not
listed here is invalid — the dev rule applies.

| Dev Rule ID | What Changes | Reason | Scope |
|---|---|---|---|
| DEV-API-03 | The endpoint list in `PROJECT.md` §7 is mounted under `/api/v1`. The spec's list was written before the version prefix was adopted. | The prefix keeps a future contract change from breaking the frontend; the spec is the older document. Decision 14 in [decisions.md](decisions.md) | backend |
| DEV-API-02 | A score has no business key, so its surrogate id is addressed as `{id}` in the path. Jobs and annotations are addressed as `{job_id}` and `{annotation_id}`. | The rule requires a real name only for a business key; a score is identified by nothing but its id. | backend |
| DEV-FMT-05 | Dates and numbers follow `en-HK`. Score data — titles, lyrics, chord symbols, numbered notation labels — is shown in the language it was recognised in and is not formatted as English text. | The tool handles Chinese songbooks; translating the score would corrupt it. See [PRJ-MUS-14](music-rules.md) | frontend |
| DEV-UI-17 | The rule as written in the ported set says "data stays English". Here, the chrome goes through `t(key)` and the **score data keeps its own language**. | The data is the music; it is not translated. | frontend |
| DEV-UI-03 | A file picker is a hidden native `<input type="file">` inside a MUI `<Button component="label">`. | MUI has no file-picker component: `TextField type="file"` renders a native input as well, and the browser's own picker cannot be drawn by hand. The button around it is MUI, and the input is hidden — the native input is the one part of the picker the browser owns. | frontend |
| DEV-TOOL-01 | The ported set runs the backend through Docker Compose on a shared runner. Here, `make` wraps `docker compose` and everything — including the tests — runs in the container on the local machine. | The project has no CI and no shared environment; the containers exist for reproducibility, not for deployment. Decision 11 | all |
| DEV-GIT-07 | The ported set assigns a review tier with a number of reviewers. Here the tiers decide how much care a change needs — there is one author and no CODEOWNERS. | A single-user project has no reviewers to assign. | all |

---

## Ported rules that were dropped

These rules exist in the FEHD-IDAI set and do not apply here. Their IDs are retired and are never
reused ([DEV-DOC-05](../dev/doc-maintenance.md)).

| Ported ID | Why it was dropped |
|---|---|
| DEV-DB-01 … DEV-DB-14 (SQLAlchemy/Alembic/PostGIS/roles) | Replaced by `DEV-STOR-01` … `DEV-STOR-14`: SQLite, one file, no roles, no row-level security. |
| DEV-SEC-04 … DEV-SEC-13 (authorisation, session, CSRF, RLS, security headers) | There are no accounts and no remote users. The local boundary is loopback binding plus the origin check (`DEV-SEC-05`, `DEV-SEC-06`). |
| DEV-WRK-01 … DEV-WRK-09 (cron worker) | There is no scheduled task. The background work is the recognition job: `DEV-JOB-01` … `DEV-JOB-10`. |
| The ported set's map and chart rules | No maps and no charts in the first version. The score canvas has its own rule (`DEV-UI-14` in this project), and the ported IDs they occupied are retired here rather than reused. |

---

## Format

```
| DEV-XXXX-NN | <what changes> | <why> | backend / frontend / ml / all |
```

When a dev rule is deprecated, update any override that references it in the same commit.
