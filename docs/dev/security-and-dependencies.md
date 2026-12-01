# Security and dependencies

Input handling, local-only exposure, data protection and dependency policy.

---

## Input

### DEV-SEC-01 — MUST: Validate at the boundary

Validate user input at the API (Pydantic) and everything from outside at the client boundary
(file uploads, external API responses, OMR engine output). Inside, trust internal code and
framework guarantees.

### DEV-SEC-02 — MUST NOT: Build SQL from strings

Use bound parameters or SQLAlchemy expressions.

```python
await session.execute(text("SELECT * FROM score WHERE score_id = :id"), {"id": score_id})  # good
await session.execute(text(f"SELECT * FROM score WHERE score_id = '{score_id}'"))          # injection
```

### DEV-SEC-03 — MUST NOT: Execute dynamic code

No `eval()`, `exec()`, `Function()` or similar on any input — including an OMR engine's output
and a Vision LLM's answer.

### DEV-SEC-04 — MUST: Validate every uploaded file

The upload endpoint checks the content type against the allowed list (PDF, PNG, JPG), the file
size against the limit in settings, and that the payload is actually the format it claims. The
file name is discarded and replaced by a generated id; the original name is kept as metadata
only. A file that fails any check is rejected with `415 UNSUPPORTED_FILE` or `413 FILE_TOO_LARGE`.

## Local-only exposure

### DEV-SEC-05 — MUST: The backend binds to loopback only

The API listens on `127.0.0.1` inside the container and the published port is bound to
`127.0.0.1` on the host. The compose file publishes no port on `0.0.0.0`. This project has no
accounts and no authorisation — loopback binding is the boundary that keeps it a personal tool.

### DEV-SEC-06 — MUST: A write must come from the app's own page

A local server is still reachable from a page the browser loaded from the internet, so every
unsafe method checks the `Origin` header against the app's own origin and rejects a mismatch
with `403 UNTRUSTED_ORIGIN`. The check lives in `backend/app/core/origin.py` and is applied by
the write routes.

### DEV-SEC-07 — MUST: No third-party asset at run time

The application is offline by default. The frontend loads no script, font, stylesheet or image
from a third-party host; the Content-Security-Policy allows only the app's own origin. Verovio's
WASM, the SoundFont and the music fonts are bundled or mounted locally. A new external host is a
reviewed change to the policy, not a URL in a component.

## Data protection

### DEV-SEC-08 — MUST NOT: Commit uploaded scores or samples

`samples/`, `data/` and `models/` are git-ignored — keep those lines. Uploaded scores are
copyrighted material and are never redistributed, not even as test fixtures.

### DEV-SEC-09 — MUST NOT: Log or return file contents or absolute paths

Log the score id, the note count and the byte size — not the score's contents and not a path
that leaks the developer's home directory ([DEV-ERR-07](error-handling-and-logging.md)).

### DEV-SEC-10 — MUST: An exported file is written to `data/exports/`

Exports are written under the data directory with a generated name, served from there, and
cleaned up by the job that created them. An export never lands in a temporary directory that
the operating system may clear at an inconvenient moment.

## Dependencies

### DEV-SEC-11 — MUST: Justify a new dependency

First check whether an existing dependency does the job; put the justification in the commit. A
new dependency that changes how the container is built is reviewed separately.

### DEV-SEC-12 — MUST: The Vision LLM fallback is opt-in and announced

No score, image or text leaves the machine unless the Vision LLM is switched on in settings
([DEV-CFG-08](config-and-secrets.md)). When it is on, the settings screen states that images are
sent to a third-party service. Its API key lives in `docker/.env` only, and the daily call cap
is enforced in code, not by good intentions.

### DEV-SEC-13 — MUST NOT: Remove protective direct pins

A library pinned directly because its behaviour matters stays pinned directly, even when another
package also pulls it in. `defusedxml` for XML parsing and `music21`'s pinned version are
examples.

### DEV-SEC-14 — MUST: Prove a dependency unused before removing it

The commit shows a search over the repository and adds an entry to
[`decisions.md`](../project/decisions.md) — lock files and notebooks can hold stale references.
