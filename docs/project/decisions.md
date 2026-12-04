# Decisions

Recorded decisions, with the reason. A decision that is still waiting for an answer lives in
[`open-decisions.md`](open-decisions.md).

| # | Date | Decision | Reason |
|---|---|---|---|
| 1 | 2026-11-30 | MusicXML is the single source of truth | One document for display, transposition, playback and export; everything else is derived. [PRJ-MUS-01](music-rules.md) |
| 2 | 2026-11-30 | The octave baseline is `1 = C4`, defined once | Numbered notation is relative; MusicXML is absolute; exactly one place may hold the mapping. [PRJ-MUS-02](music-rules.md) |
| 3 | 2026-11-30 | Local-first ML; the Vision LLM is an opt-in Phase 3 fallback | The tool is personal and offline by default; a cloud model is a last resort, not the main path. [PRJ-MUS-14](music-rules.md) |
| 4 | 2026-11-30 | Image recognition is the main path | Of the 12 samples only 2 are digitally native; the rest are images. `PROJECT.md` appendix B |
| 5 | 2026-11-30 | The annotation layer anchors to note IDs, with a coordinate adapter | Pixel anchors break on transposition and re-layout; one adapter keeps the staff SVG and the numbered notation DOM in step. [PRJ-MUS-05](music-rules.md) |
| 6 | 2026-11-30 | Staff OMR uses an existing engine behind an adapter | Training a staff OMR model is out of scope; Audiveris / oemer / homr are compared in Phase 0 |
| 7 | 2026-12-01 | The engineering rules are ported from FEHD-IDAI's `docs/dev` set | The mechanism (rule IDs, MUST/SHOULD, precedence, overrides, changelog) fits and the stack-specific rules are rewritten. This file's port log is in [`docs/CHANGELOG.md`](../CHANGELOG.md) |
| 8 | 2026-12-01 | The frontend uses MUI + Emotion | Keeps the styling rules from the ported set applicable, and the panels around the score canvas are ordinary application UI |
| 9 | 2026-12-01 | The frontend's API types are generated from the OpenAPI spec | FastAPI → `contracts/backend/openapi.json` → `schema.d.ts`; no hand-written mirror of a DTO |
| 10 | 2026-12-01 | Python is managed with uv, in a single root `pyproject.toml` | The backend and the ML pipeline share the lock file; the inference machine needs one install step |
| 11 | 2026-12-01 | Everything runs in Docker, `linux/arm64` | Both machines are ARM64, so one image set serves the Mac mini and the DGX Spark; a host install drifts from the image |
| 12 | 2026-12-01 | There is no CI pipeline | A single-user, single-machine project; the definition of done runs locally. `PROJECT.md` appendix |
| 13 | 2026-12-01 | SQLite with SQLAlchemy 2.0 async | The data is one user's scores; a file that can be copied is a better backup than a server. `PROJECT.md` §2.7 |
| 14 | 2026-12-01 | The API binds to loopback and is mounted under `/api/v1` | No accounts means loopback binding is the boundary; the version prefix keeps a future change from breaking the frontend |
| 15 | 2026-12-01 | A transposition moves to the closest key, and the notes follow that key | Up a minor second from C major is D flat; down a minor third is A major. The alternative — spelling the notes by the direction of the interval — would need two rule sets and would surprise the user. The accidental preference overrides it when it is set. [PRJ-MUS-03](music-rules.md) |
| 16 | 2026-12-01 | A duration is counted in quarter notes | The unit `PROJECT.md` §5.2 uses: a plain digit is a quarter, one underline is an eighth, two are a sixteenth. [PRJ-MUS-03](music-rules.md) |
| 17 | 2026-12-01 | The staff engines and the numbered detector report what is missing instead of pretending | Neither the OMR engines nor the trained model is in the repository. The adapter lists the engines that are installed, and the job fails with a readable error — a silent empty score would cost the user more time than a clear message. [PRJ-MUS-01](music-rules.md) |
| 18 | 2026-12-04 | The staff engine is homr, and no Java virtual machine is installed | homr is pure Python and runs on ONNX Runtime, so the engine is one pip install on `linux/arm64` with no JVM in the image. Audiveris needs a JVM, which the ARM64 images would carry. oemer stays in the adapter as the alternative but pulls `onnxruntime-gpu` into an image with no GPU. [docs/omr-evaluation.md](../omr-evaluation.md) |
| 19 | 2026-12-04 | The engine's weights are fetched once and linked into the engine's own folder | homr reads its weights from beside its installed code, and the file names carry the commit of the model they were trained on. The names are read from the engine rather than written down, and the weights live in the mounted `models/` folder, so the image carries no data (DEV-TOOL-12). `make omr-models` fetches them |
| 20 | 2026-12-04 | A score that came from an engine gets its note ids on the way in | The engine writes the music, not the bookkeeping. The ids are derived from where the note sits in the score, so they are the same every time the score is read and they survive a transposition or a re-engraving — which is what the annotation layer and the lyrics bind to (PRJ-MUS-05) |
| 21 | 2026-12-04 | The correction interface shows the uploaded file beside the page that was read | The recognition reads a preprocessed page, and the boxes belong to it — but the user needs to see what they uploaded against what was read, and the preprocessing (deskew, threshold) can lose what was there. The page keeps its boxes; the uploaded file is beside it (PRJ-MUS-07) |
| 22 | 2026-12-04 | A score can be renamed | The name of a recognised score is whatever the file was called; the user knows what the piece is really called. The name is kept on the server, and an empty name leaves the score without one rather than with a blank row |
