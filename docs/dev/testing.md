# Testing

What to test, where tests live, and what the default suite may touch. Test names follow
[naming.md](naming.md).

---

| Level | Scope | Tools | Count |
|---|---|---|---|
| Unit | Pure functions, services with fakes | pytest | Most |
| Integration | Jobs, the database, the export path — with a temporary `data/` | pytest, `pytest-asyncio` | Fewer |
| Contract | OpenAPI spec freshness | CI script | Automated |
| Model | Detection and recognition accuracy | `ml_pipeline/evaluate` | On demand |
| Frontend | Adapters, view switching, forms | Vitest + React Testing Library | Beside the source |
| Accessibility | Each screen, in a browser | Playwright + axe-core | One per screen |

## Rules

### DEV-TEST-01 — MUST: pytest, pinned, run by `make test`

`pytest` is `==` pinned in the `test` optional-dependency group.

### DEV-TEST-02 — MUST: See every new test fail once

Break the code and watch the test go red before trusting it green.

### DEV-TEST-03 — MUST NOT: Network, model weights or the real `data/` in the default suite

The default suite uses a temporary database and fixtures written by the test. A test that needs
model weights, a real sample score or the developer's `data/` folder is marked
`@pytest.mark.integration` or lives in `ml_pipeline/evaluate` and never runs under `make test`.

### DEV-TEST-04 — MUST: Tests never touch the developer's `data/`

Every test that writes points `SMC_DATABASE_PATH` at a temporary file. A test that can delete the
user's scores is a test that will.

### DEV-TEST-05 — MUST: One flat test file per module

`backend/tests/test_<module>.py`, named after the module under test
(`backend/app/transpose/pitch.py` → `backend/tests/test_pitch.py`). Group a large module's tests
as `test_<module>_<aspect>.py`.

### DEV-TEST-06 — MUST: Test the music logic and the pure functions

The transposer's pitch spelling, the key-signature maths, the duration arithmetic, the grammar
checker's rules, the numbered-notation symbol mapping, the geometry assembly and the error mapping. These
are the parts with no user interface and the most expensive to get wrong.

### DEV-TEST-07 — MUST: Test the numbered notation round trip

Numbered notation → MusicXML → numbered notation must preserve pitch and duration, with the octave baseline
explicitly verified ([PRJ-MUS-04](../project/music-rules.md)). The staff round trip gets the
same treatment.

### DEV-TEST-08 — MUST: Test the grammar checker with deliberately broken scores

A score with a wrong beat count, an unmatched repeat sign or a two-octave jump must be flagged.
A checker that never fails has not been tested.

### DEV-TEST-09 — SHOULD: Test API routes

Route tests use httpx over the ASGI app with `dependency_overrides` for the session dependency.

### DEV-TEST-10 — SHOULD: Meaningful coverage, not a percentage

Cover business logic and edge cases. A test that asserts nothing is worse than no test.

### DEV-TEST-11 — MUST: The default suite leaves no artefact behind

No file outside the temporary directory, no row in the developer's database, no model file in
`models/`.

## Frontend tests

Vitest + React Testing Library, tests beside the source as `*.test.ts(x)`, no `__tests__`
folders. First targets: the coordinate adapter, the view switch, the correction UI's
note-to-bbox highlight, the transpose form.

### DEV-TEST-12 — MUST: The coordinate adapter is tested

The adapter maps a note ID to a position for both notations. A test asserts that an unknown note
ID resolves to "no position" rather than to a stale one.

### DEV-TEST-13 — SHOULD: No snapshot tests of whole screens

A snapshot of a whole screen changes on every style tweak and nobody reads the diff. Assert the
behaviour instead.

## Accessibility checks

axe-core finds only part of WCAG.

### DEV-TEST-14 — MUST: Every frontend screen is in the accessibility suite

The suite scans every route that has no path parameter, so a new screen needs no edit. A screen
with a parameter, or a state reached by interaction (a dialog, a tab), gets its own test. A
WCAG 2.0/2.1/2.2 A/AA violation fails the test.

### DEV-TEST-15 — MUST NOT: Read a clean axe run as conformance

Keyboard use, focus, reflow and screen-reader names need a human.

## Model evaluation

### DEV-TEST-16 — MUST: Model accuracy is measured on real samples and written down

`ml_pipeline/evaluate` reports the measure accuracy and the note accuracy over the real sample
set, and the numbers go into the model's metrics file ([DEV-ML-08](ml-pipeline.md)). A model
without a recorded measurement does not ship.

### DEV-TEST-17 — MUST: The end-to-end suite runs on a stack of its own

The suite drives a real browser against a real API and a real web server. It runs on a
stack of its own — `api-e2e`, `web-e2e` and `e2e` in `docker/compose.yaml` — with a database
of its own, so the scores it imports never reach the developer's library (DEV-TEST-04).

`make check` runs it, so the definition of done covers the interface as well as the code.
