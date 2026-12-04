# Dependencies

Every dependency, pinned, with its licence and its maintenance status. `PROJECT.md` §8 asks for
the versions, the licences and the maintenance status to be re-confirmed in Phase 0 — this is
that record. Re-check it whenever a version is bumped.

**Checked:** 2026-12-01. Every pin below is the latest release on that date; none of them is a
yanked release.

---

## Backend

| Package | Version | Licence | Status |
|---|---|---|---|
| fastapi | 0.165.0 | MIT | current |
| uvicorn | 0.55.0 | BSD-3-Clause | current |
| pydantic | 2.14.4 | MIT | current |
| pydantic-settings | 2.16.3 | MIT | current |
| sqlalchemy | 2.1.9 | MIT | current; `greenlet` comes with the `asyncio` extra |
| aiosqlite | 0.22.1 | MIT | current |
| alembic | 1.20.1 | MIT | current |
| httpx | 0.29.0 | BSD-3-Clause | current; also the test client |
| python-multipart | 0.0.34 | Apache-2.0 | current; required by the upload endpoint |
| pytest | 9.2.0 | MIT | current |
| pytest-asyncio | 1.5.0 | Apache-2.0 | current |
| ruff | 0.17.6 | MIT | current |

## Music, imaging and inference

These sit in optional extras, so the backend image stays small until the phase that needs them
(DEV-TOOL-12).

| Package | Version | Extra | Licence | Status |
|---|---|---|---|---|
| music21 | 10.5.2 | `music` | BSD-3-Clause | current; the grammar checker, the transposer and the chord parser |
| pymupdf | 2.2 | `imaging` | **AGPL-3.0** or commercial | current; see the licence note below |
| opencv-python-headless | 4.13.0.92 | `imaging` | Apache-2.0 | held at the 4.x line — the staff engine asks for `<5`, so one OpenCV serves both |
| onnxruntime | 1.32.0 | `inference` | MIT | current; CPU runtime, `linux/arm64` wheels |
| numpy | 2.5.5 | `inference` | BSD-3-Clause | current |
| homr | 0.7.1 | `omr` | **AGPL-3.0** | current; the staff engine — pure Python on ONNX Runtime, no Java virtual machine |

### Licence note: PyMuPDF

PyMuPDF is AGPL-3.0 or a commercial licence. Like homr (`PROJECT.md` §8), this is acceptable
for personal, local, unpublished use; it would need a different decision if the tool were ever
offered as a service. The alternative is `pypdfium2` (Apache-2.0, PDFium), which reads and
renders pages but does not expose vector paths — the path the numbered-notation route needs
(§4.3 Route 0).

### Licence note: homr

homr is AGPL-3.0. The engine was chosen over Audiveris because it needs no Java virtual
machine — it is pure Python and runs on ONNX Runtime, which keeps the image free of a JVM
and makes `linux/arm64` a single pip install. The licence carries the same weight as
PyMuPDF's for personal, local, unpublished use, and would need a different decision if the
tool were ever offered as a service.

### The engine's model weights

homr reads its weights from its own installed package, so they are linked into place from
the mounted `models/` folder (`backend/app/omr_staff/weights.py`) rather than baked into the
image (DEV-TOOL-12). `make omr-models` fetches them once; the files carry the commit of the
model they were trained on, so the names are read from the engine rather than written down.

## Frontend

| Package | Version | Licence | Status |
|---|---|---|---|
| react / react-dom | 19.3.1 | MIT | current |
| react-router-dom | 7.18.7 | MIT | current |
| @mui/material | 9.6.0 | MIT | current |
| @emotion/react / styled | 11.14.0 / 11.14.1 | MIT | **maintenance mode** — see the note below |
| vite | 8.4.0 | MIT | current |
| @vitejs/plugin-react | 6.3.0 | MIT | current |
| typescript | 7.0.2 | Apache-2.0 | current (the native compiler) |
| vitest | 5.1.2 | MIT | current |
| @testing-library/react | 16.3.3 | MIT | current |
| @testing-library/jest-dom | 8.0.0 | MIT | current |
| jsdom | 31.0.1 | MIT | **maintenance mode** |
| axe-core | 4.14.0 | MPL-2.0 | current; the accessibility checks of the end-to-end suite |
| oxlint | 1.95.0 | MIT | current; one release behind the newest — see the note below |
| verovio | 6.4.1 | LGPL-3.0 | current; the staff renderer |
| @fortawesome/free-solid-svg-icons | 7.3.1 | CC-BY-4.0 (icons), MIT (code) | current; the icon set — the paths are bundled into the build, so no host is contacted at run time (DEV-UI-19) |
| @playwright/test | 1.60.0 | Apache-2.0 | current; the end-to-end suite |
| tone | 15.1.22 | MIT | current, slow-moving |
| @tonejs/midi | 2.0.28 | MIT | current |

### The oxlint pin

oxlint is one release behind the newest. pnpm's supply-chain policy rejects a package published
less than 24 hours ago, and the newest oxlint was published on the day this was written. Rather
than relax the policy or pin a per-platform exclusion list, the newest release that the default
policy accepts is pinned. The linter moves a version at a time, never a policy.

### Maintenance-mode note: Emotion and jsdom

Emotion is in maintenance mode — MUI ships it, but new styling features land elsewhere. This is
acceptable while MUI's default engine is Emotion; if a MUI major drops it, DEV-UI-01 and DEV-UI-02
have to be rewritten with the replacement, and that is a rule change, not a refactor.

jsdom is in maintenance mode. It is the test environment only; a browser (Playwright) is the
answer if the accessibility suite needs a real engine.

## Runtimes

| Runtime | Version | Support ends | Note |
|---|---|---|---|
| Python | 3.12 | 2028-10 (security fixes) | The image base is `python:3.12-slim`; the lock file pins `==3.12.*` |
| Node | 24 (LTS "Krypton") | 2028-04 | The image base is `node:24-slim`; Vite needs `>=22.12`, Vitest needs `^22.12 \|\| ^24` |
| SQLite | 3.x (in the `python:3.12-slim` base) | follows the base image | One file under `data/` |

Both the Mac mini and the DGX Spark are ARM64, so one `linux/arm64` image set serves both
(DEV-TOOL-11).

## Rules that apply

- A version is bumped in its own change, with the lock file refreshed and the definition of done
  re-run (DEV-TOOL-02, DEV-TOOL-04).
- A new dependency needs a justification in the commit (DEV-SEC-11).
- A dependency that is pinned directly for a protective reason stays pinned directly
  (DEV-SEC-13) — `greenlet` comes from `sqlalchemy[asyncio]`, and `numpy` is pinned so the
  imaging and inference extras resolve to one version.
- A licence that changes the terms of use is a decision, not a bump: it goes into
  [`decisions.md`](project/decisions.md).
