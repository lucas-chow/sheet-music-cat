# Job pipeline

Background recognition jobs: upload → preprocess → recognise → validate → save.

---

## The pipeline

```text
upload ──► ingest (PDF → images, preprocess) ──► recognise (staff OMR | numbered-notation ML)
       ──► assemble (MusicXML) ──► grammar check (music21) ──► save (score + raw OCR)
```

The upload route returns a `job_id` immediately; the browser polls the job. The work never
happens inside the request that started it.

---

## Rules

| ID | Level | Rule |
|---|---|---|
| DEV-JOB-01 | MUST | Every recognition run is a job with a persisted status, a stage and a progress record. The status is one of `QUEUED`, `RUNNING`, `DONE`, `FAILED`, `CANCELLED`. |
| DEV-JOB-02 | MUST | The job runs off the request path. A `POST /scores/upload` returns `201` with a `job_id` and nothing else. |
| DEV-JOB-03 | MUST | A job is idempotent by content hash. The same file uploaded twice reuses the finished score instead of recognising it again ([DEV-API-12](api-contract.md)). |
| DEV-JOB-04 | MUST | The job record survives a restart. It lives in the database, not in memory, so an interrupted run is visible as `FAILED` with its last stage, not as a job that vanished. |
| DEV-JOB-05 | MUST | A job has a maximum runtime. On timeout it stops, logs the stage it was in and is marked `FAILED`. |
| DEV-JOB-06 | MUST | The stage transitions are explicit and logged with `job_id=` ([DEV-ERR-08](error-handling-and-logging.md)). A stage that changes without a log line is a bug. |
| DEV-JOB-07 | MUST | Progress is polled, not pushed. `GET /jobs/{job_id}` returns the status, the stage and the percentage; the frontend polls it ([DEV-UI-11](frontend-ui-conventions.md)). |
| DEV-JOB-08 | MUST | A job writes the raw OCR result before it writes the corrected score. The raw result is never overwritten by a later run ([DEV-STOR-13](storage-and-persistence.md)). |
| DEV-JOB-09 | SHOULD | The daily Vision LLM call cap is enforced in code, against a counter in the database, not by a convention. |
| DEV-JOB-10 | MUST | A cancelled job stops at the next stage boundary and leaves the score in the state it had — a half-written score is never presented as a finished one. |

## Notes

- The heavy stages (OpenCV, music21, an OMR engine, model inference) run in a thread, not in the
  event loop ([DEV-STOR-02](storage-and-persistence.md)).
- The worker that runs the jobs is part of the backend process for now. It moves to its own
  container only when a run's memory footprint demands it — a rule change, not a refactor.
- A job that fails on one stage does not retry silently. The failure is recorded, and a manual
  re-run is an explicit action.
