# Error handling and logging

Where exceptions are caught, how to log, and what never to log.

---

## Exceptions

### DEV-ERR-01 — MUST: Raise typed errors, render at the boundary

Services and clients raise typed exceptions (`ApiError` and domain subclasses such as
`RecognitionError`, `GrammarError`, `TransposeError`). The global handlers in
`backend/app/main.py` render them as `{"detail", "code"}` ([DEV-API-10](api-contract.md)). Only
the route layer knows HTTP.

### DEV-ERR-02 — MUST NOT: Swallow exceptions

No `except: pass` or `except Exception: pass`. If you must catch broadly, log and re-raise.

| Good | Bad |
|---|---|
| `except ValueError as e: raise ApiError(422, str(e))` | `except Exception: pass` |

### DEV-ERR-03 — MUST: Specific exception types

Never raise a bare `Exception` or `RuntimeError`.

### DEV-ERR-04 — MUST: A failed recognition is a typed error, not a crash

A score the pipeline cannot read raises `RecognitionError` with the stage that failed
(`preprocess`, `omr`, `assemble`). It becomes a `424 RECOGNITION_FAILED` response and a failed
job record — never a stack trace in the browser and never a silent empty score.

## Logging

### DEV-ERR-05 — MUST: Standard logging, `key=value` messages

Every module uses `logger = logging.getLogger(__name__)`. Only
`backend/app/core/logging.py` sets handlers and format, once at startup. Pass values as
%-style arguments (never f-strings) and name each one:

```python
logger.error("omr engine failed: engine=%s score_id=%s", engine, score_id)
```

### DEV-ERR-06 — MUST: Log levels

| Level | When |
|---|---|
| `DEBUG` | Detailed diagnostics; off by default |
| `INFO` | Start/stop, threshold crossings, completed operations |
| `WARNING` | Recovered errors (retry, fallback, low-confidence result) |
| `ERROR` | Failures needing investigation |

Never use `CRITICAL`.

### DEV-ERR-07 — MUST NOT: Log secrets or personal data

Never log API keys, tokens, the contents of an uploaded score, or the path of a file under
`data/`. Log counts and sizes, not contents. Confidence scores and note counts are fine.

### DEV-ERR-08 — SHOULD: Correlation IDs

Include `score_id=` or `job_id=` in INFO-and-above lines when one exists, so one run's logs can
be traced together.
