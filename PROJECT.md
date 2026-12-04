# Sheet Music Studio — Sheet Music OCR & Editable Score Tool (v2.4)

> Upload sheet music (PDF / image) → local ML recognition (OMR / OCR) → convert into controllable HTML / SVG scores → transpose, change key signatures, add annotations, add lyrics.
> Supports both staff notation and **numbered musical notation** import, and can switch the display between numbered notation and staff notation.

**Use case: personal use only (my own practice), single-machine execution, no user accounts, fully offline by default (the Phase 3 Vision LLM fallback is opt-in).**
(Offline premise: ML model weights, SoundFonts, and fonts must be downloaded in advance or bundled into the project.)

**Primary input: printed PDF / image scores** — numbered notation, single-melody staff parts, and piano grand staves; phone camera photos are not a primary use case. See Appendix B for the sample inventory.

**Practice instruments:** Alto Sax (E♭), piano, guitar, flute.

**Execution environment:** Mac mini (M6, 32GB) as the daily development and inference machine; DGX Spark (128GB) for model training. Both run the same `linux/arm64` container images; only the accelerator differs.

**Engineering rules:** [`AGENTS.md`](AGENTS.md) is the entry point; the rules live in
[`docs/dev/`](docs/dev/) and the domain knowledge in [`docs/project/`](docs/project/).

---

## 1. Project Goals

### 1.1 Core Goals
1. Upload sheet music (primarily printed PDF; PNG and JPG also supported, multi-page).
2. **Local ML recognition**: automatically recognize and convert into structured score data, with no dependency on external APIs by default.
3. Display scores in the browser, where every note is a selectable, manipulable element.
4. Support **transposition**, **key signature changes**, **annotations on the score**, and **adding / editing lyrics**.
5. Support **numbered-notation recognition**, with conversion between numbered notation and staff notation in both directions.
6. Import MusicXML / MIDI directly (bypassing OCR); export MusicXML, PDF, MIDI, PNG.

### 1.2 Non-Goals
- No user accounts, login, permissions, multi-user collaboration, public sharing, or cloud deployment.
- No full professional typesetting software (does not replace MuseScore / Sibelius).
- No handwritten score recognition (printed material only).
- No automatic chord generation / automatic arrangement.

---

## 2. Core Design Decisions

### 2.1 MusicXML as the Single Source of Truth
All inputs (staff OMR, numbered-notation OCR, MusicXML / MIDI import, manual entry) are ultimately converted into **MusicXML**; all outputs (display, transposition, playback, export) are produced from it.

```
Staff image  ──► OMR ────────────────────────────────────────────┐
Numbered image ──► Numbered ML ──► Numbered JSON ──► Converter ──┤
MusicXML / MIDI import ──────────────────────────────────────────┤
                                                                 ▼
                                                          MusicXML ◄── user edits
                                                                 │
                                                                 ▼
           ┌─────────────┬─────────────┬─────────────┬─────────────┐
           ▼             ▼             ▼             ▼
        Staff SVG   Numbered DOM  MIDI playback Export files
```

### 2.2 Semantic Mapping Between numbered notation and MusicXML
Numbered notation uses **relative solfège** (the number is a scale degree relative to the key signature), while MusicXML uses **absolute pitch**. Rules:

- **Octave baseline**: a plain `1` defaults to **C4 (middle C)**; adjustable in settings, but there is only one definition across the whole project.
- **Transposition in the numbered-notation view**: numbers stay the same, only the `1=X` label changes.
- **Transposition in the staff view**: the actual pitches change.
- **How transposition is implemented**: directly rewrite each note's `<pitch>` and `<key>` (handling accidentals and enharmonic spelling).
- **The `<transpose>` element is NOT used for ordinary transposition**: it is MusicXML's marker for describing "transposing instruments" (where written pitch differs from sounding pitch, e.g. a B♭ saxophone), and is only used for instrument transposition (see F14 in Phase 2). Do not use it to change the key of a piece.
- **E♭ Alto Sax transposition setting**: written pitch is a major sixth above sounding pitch (`<transpose>` ≈ chromatic −9, diatonic −5); verify against the MusicXML specification and music21 during implementation.
- **Guitar**: written pitch is one octave above sounding pitch (expressed via `<transpose>` octave-change −1 or an 8vb clef).
- **Flute, piano**: no transposition needed, only the respective range and clef settings.

### 2.3 Local-First ML Approach
- Numbered notation recognition uses **traditional computer vision + lightweight ML** (object detection / classification / sequence recognition), inference must run on the Mac mini (training on the DGX Spark), and images never leave the machine.
- **Image recognition as the main pipeline**: the sample inventory shows that most inputs are images or image-based PDFs (see Appendix B). Digitally native staff PDFs (whose text layer is a music font) are also currently rendered to images and then go through OMR; only "digitally native numbered-notation PDFs" take the direct-parse route (§4.3 Route 0).
- **The Vision LLM is a Phase 3 fallback (opt-in)**: not used in Phase 0–2, so the pipeline is fully offline. If local numbered-notation recognition proves too difficult, Phase 3 switches to a Vision LLM as the first step (see §4.3 Route D); when enabled, images are sent out and must be explicitly turned on in settings.

### 2.4 Automatic Music-Theory Validation + Manual Correction
- OCR output is post-processed and validated by `music21` (beat counts per measure, abrupt pitch jumps, etc., see §4.4).
- Every recognition result carries a **confidence score** and a **bounding box (bbox)**; low-confidence items are marked in red.
- Correction UI: original image ↔ recognition result side by side; clicking a note automatically draws that note's bbox on the original image.

### 2.5 Annotation / Score Separation, Anchored by Logical IDs
- Annotations are stored as standalone JSON, anchored to "measure ID + note ID"; **pixel coordinates are never used as anchors**.
- Note IDs are generated once at import / recognition time, written into the MusicXML `id` attribute, and then stay unchanged, so annotations survive transposition, re-layout, and re-OCR.
- **Dual-view coordinate adapter**: the frontend uses an adapter layer that unifies element positions from the Verovio SVG and the numbered notation DOM into a "note ID → screen coordinates" mapping; the AnnotationLayer only consumes this interface.

### 2.6 Non-Destructive Editing and Versioning
A score keeps three layers of data, none of which overwrites another:
1. **Raw OCR results** (read-only)
2. **Corrected version** (MusicXML after manual fixes; the main editing target)
3. **Display settings** (transposition in semitones, target key, view type, accidental preference) — affects only display and export
- Undo / redo (command pattern) and autosave are provided.
- On re-OCR, already-corrected measures are preserved via the stable note IDs.

### 2.7 Local, Single User
- No user table; SQLite plus a local `data/` folder, backup = copy the folder.
- The backend listens only on `127.0.0.1`; settings and (optional) API keys go in `.env`, never into version control.

---

## 3. Feature List and Development Phases

### Phase 0: Spike (validate feasibility first, then build at scale)
| Item | Description |
|------|------|
| Sample collection | Already have 12 (4 numbered notation, 4 single-melody staff, 4 piano grand staves; see Appendix B); target is 20. The numbered-notation samples come from 2 sources, enough for an initial feasibility assessment; more sources will be added later |
| OMR engine bake-off | **homr chosen** — pure Python on ONNX Runtime, no Java virtual machine; results in `docs/omr-evaluation.md` |
| OMR stress test | Test each engine with a handwriting-style font (Can't Help Falling in Love), a small low-resolution image (Castle in the Sky), and a sample with a website watermark; record failure modes |
| PDF type check | **Initial check done (3 PDFs)**: 2 are digitally native staff notation (with music-font text and vector paths), 1 is a pure image PDF; all 4 numbered-notation samples are website-downloaded images with no usable text layer. Conclusions in Appendix B |
| Numbered notation feasibility | Use the 4 real numbered-notation samples as a validation set: measure the gap between a detector trained on synthetic data and real scores, and pre-assess whether Phase 3 needs the Vision LLM fallback (go / no-go criteria in §4.3); if digitally native numbered-notation PDFs become available later, re-evaluate direct parsing |
| Watermark handling | EasyPiano.hk numbered-notation pages have a large light-gray logo overlaid on the score; test whether threshold / color filtering can remove it without damaging thin lines and octave dots |
| Technical validation | Verovio transposition; finalize the numbered-notation DSL and the octave baseline |

### Phase 1: MVP (core skeleton and staff notation)
| # | Feature | Description |
|---|------|------|
| F1 | Upload and import | PDF / image upload; direct MusicXML / MIDI import (bypasses OCR, serves as the baseline) |
| F2 | Staff OMR | Image → open-source OMR → MusicXML; covers single-melody parts and piano grand staves (grand-staff accuracy is lower, compensated by the correction UI) |
| F3 | Score display | MusicXML → SVG (Verovio), notes are clickable; supports grand staves (multiple staves, multiple voices) |
| F4 | Music operations | Transpose by semitone count or to a target key; change key signature with correct accidental handling |
| F5 | Playback and storage | MIDI playback (notes highlighted); SQLite autosave, undo / redo |

### Phase 2: Annotations, Lyrics, and Practice
| # | Feature | Description |
|---|------|------|
| F6 | Interactive annotations | Text, highlighter, fingering, dynamics, freehand drawing; stays aligned after transposition |
| F7 | Smart lyrics | Click a note to type, or paste a whole line and align it; OCR lyrics are aligned to notes by **character X coordinate** (not simply in order) |
| F8 | Practice aids | **The core feature of personal practice, prioritized within Phase 2**: range suggestions (recommend keys based on the selected instrument / vocal range; if a numbered notation header states a male / female key, use it as the initial suggestion), guitar capo suggestions (find an easy-to-play chord shape for a given chord), A-B loop, count-in, metronome, tempo-variable playback (without changing pitch), per-part / per-voice mute and solo (e.g. right hand only or melody only) |
| F13 | Chord symbols | **Pulled forward from Phase 4**: display chord names, converted along with transposition (the numbered notation and lead-sheet samples both carry chords, and leaving chords unchanged after transposition would mislead). Must support the advanced notations found in the samples: maj7(#11), 7(sus4), add9, slash chords (C/E), bracketed alternative chords (E), N.C. |
| F14 | Instrument transposition | **Pulled forward from Phase 4**: convert between sounding pitch and written pitch, covering my instruments: Alto Sax (E♭), guitar (written one octave up), flute and piano (no transposition, range and clef settings only); this is where `<transpose>` is used |

### Phase 3: Numbered-notation ML recognition (the project's focus)
| # | Feature | Description |
|---|------|------|
| F9a | Numbered-notation OCR (local ML) | Image → local ML → numbered-notation JSON → MusicXML; at the start of Phase 3, validate first with the 4 real numbered-notation samples |
| F9b | Numbered-notation OCR (Vision LLM fallback) | Opt-in: if the go / no-go decision concludes local ML is too hard, ship this first; output numbered-notation DSL → validate with the music-theory checker → MusicXML (see §4.3 Route D) |
| F10 | Numbered-notation view | Toggle numbered notation / staff notation / side-by-side for the same score; the data structure supports multiple voices from the very beginning (e.g. 〈小酒窩〉 has male / female two-voice parts) |
| F11 | Linked correction | Click a note to draw the recognition-time bbox as a red box on the original image; low-confidence items can be jumped through one by one |

### Phase 4: Polish
| # | Feature | Description |
|---|------|------|
| F12 | Note editing | Add / delete notes, change pitch, change duration, add accidentals |
| F13+ | Chord editing | Manually add / modify chords (display and transposition linkage already shipped in F13 in Phase 2) |
| F15 | Performance mode | **On hold** (currently for my own practice, so not a priority): hide the UI, large high-contrast fonts, Bluetooth page-turning pedal (most pedals emulate PageUp / PageDown or arrow keys), auto-scroll |
| F16 | Export | MusicXML, PDF, MIDI, PNG |

---

## 4. OMR / OCR Pipeline Design

### 4.1 Shared Preprocessing
0. **PDF source classification**: when a PDF is uploaded, first count the text layer, embedded images, and vector paths, and split into three categories:
   - Digitally native **staff notation** (text layer is music-font characters): render to a 300 DPI image and go through §4.2 OMR. Direct parsing would require building a character mapping table for every music font, and is listed as a later optimization.
   - Digitally native **numbered notation** (has a readable numeric text layer): take the §4.3 Route 0 direct-parse path.
   - **Image-based PDFs / images**: render to a 300 DPI image and continue with the steps below.
1. Grayscale conversion, denoising, binarization (image inputs only). The large light-gray watermarks on numbered-notation pages (such as the EasyPiano.hk logo) are removed via threshold / color filtering, and it must be verified that thin lines and octave dots are not damaged.
2. **Geometric correction**: perspective correction and page dewarping, enabled only when the input is a phone photo or an obviously skewed scan; clean printed PDFs usually need nothing. Staff OMR depends heavily on horizontal staff lines, so skew must be corrected.
3. **Layout segmentation**: split line by line using a horizontal projection profile.
4. **Multi-page merging**: compose into one continuous score, join measures across pages, and filter out page numbers and headers / footers.
5. **Metadata recognition**: title, composer, tempo, time signature, key signature. Numbered-notation headers often contain an info box (rhythm, timbre, tempo, range, male / female key), which is captured as well. Music-font text layers are untrustworthy (e.g. `D=90` is really ♩=90, `E∫` is really E♭, Chinese titles come out garbled), so the title and tempo rely on visual OCR.
6. **Score type classification**: chosen manually in the beginning; on mixed pages, regions can be selected and processed separately.
7. The correction UI displays the "**post-preprocessed image**", and bboxes share its coordinate system, avoiding coordinate-conversion errors.

### 4.2 Staff OMR
- Use off-the-shelf engines that output MusicXML; do not train from scratch.
- **Chosen: homr** — pure Python, runs on ONNX Runtime, so no Java virtual machine is needed. **oemer** stays as the alternative. Both sit behind an adapter so they can be swapped.

### 4.3 Numbered-notation ML (this project's focus and hardest part)
There is currently no mature open-source numbered-notation OMR, so we build the pipeline ourselves.

**Route 0: direct parsing of digitally native numbered-notation PDFs** (only applicable to digital numbered notation with a text layer; the current numbered-notation samples are images, so this is not yet the main pipeline)
- Use PyMuPDF to read text fragments on the page (digits `0–7`, lyrics, `1=C`, time signatures) with their coordinates, plus vector paths (line segments = barlines / duration underlines / extension lines, small dots = octave dots / augmentation dots).
- Assemble them into numbered-notation JSON using geometric relationships (same rules as the "Route A assembly logic" below); `bbox` comes straight from the PDF coordinates, so it is exact and requires no training.
- Limitation: if the authoring software converted text to outline curves, or the whole page is an embedded image, there is no text layer and we must fall back to the ML routes below.
- Current status: the numbered notation sample already inspected (〈追 / "Chase"〉) is a low-resolution image with no usable text layer (see Appendix B). Once more numbered-notation PDFs are obtained, re-evaluate what share of real-world input this route can cover.

**Synthetic data generator (solves the lack of a training set)**
- Generate large numbers of numbered notation images with the LilyPond numbered-notation generator + GNU LilyPond.
- **Ground truth = the generator's input text** (then converted to numbered-notation JSON); if detection boxes are needed, symbol positions can be obtained from LilyPond's SVG output.
- Add data augmentation: rotation, perspective, blur, noise, paper texture, JPEG compression, font / line-width variation.
- **The domain gap is the main risk**: LilyPond-typeset numbered notation differs from real songbooks / pop charts in fonts, spacing, and symbol style. Real samples must be mixed in (even if only a few dozen are hand-annotated), and **only real samples may be used as the validation set** — accuracy on synthetic data alone is not evidence.

**Recognition routes for scanned / image inputs (decided after Phase 0)**
- **Route A: object detection (YOLO)** [recommended]
  Detect the bboxes of digits `0–7`, octave dots, duration underlines, extension lines `-`, augmentation dots, and barlines; then assemble them by geometric relationships (e.g. a dot above the digit with overlapping X → an octave up; the number of underlines → eighth / sixteenth notes).
- **Route B: per-note column classification**
  Use OpenCV to cut out the vertical strip of each note, split it into upper / middle / lower zones, and use a lightweight CNN to determine octave dot, digit, and underline separately.
- **Route C: sequence recognition (CRNN / TrOCR)**
  Treat a line of numbered notation as a text sequence and convert it end-to-end into a numbered-notation DSL.
- **Route D: Vision LLM (Phase 3 fallback, opt-in)**
  If the local routes cannot meet the go / no-go criteria, handle numbered notation with a Vision LLM first: crop the image line by line → output a numbered-notation DSL (§5.3) → validate with the §4.4 music-theory checker (beat counts, brackets, syntax); retry or mark in red on failure → convert to MusicXML. Results are cached by image hash, with a daily call cap. Limitation: a Vision LLM does not provide reliable bboxes, so linked correction can only work at the "line / measure" level (supplemented by the local layout segmentation).
- **Go / no-go criteria (provisional; validate with the 4 real numbered-notation samples at the start of Phase 3)**: if the local routes reach a measure accuracy < 70%, or the estimated annotation / training cost is too high → ship with Route D first, while the local model accumulates correction data and catches up.
- Phase 0–2 do not use a Vision LLM (see §2.3).

**Additional requirements revealed by the real numbered-notation samples (〈追〉 and the three EasyPiano.hk files)**
- Low resolution, JPEG compression artifacts, and website watermarks: the augmentation of the synthetic data must cover these conditions.
- Chord boxes above the digits (Latin letters with superscripts such as `m7`, `7`): handled with text OCR and bound to notes by X coordinate.
- Multiple lyric lines below the same staff (`(1)` `(2)`), plus section labels (rehearsal marks A, D) and tempo changes (♩=72 → ♩=90, `rit.`).
- Double underlines (sixteenth notes), sharps, slurs, and octave dots all appear at once, so the geometric assembly logic must cover them.
- The three EasyPiano.hk files share a consistent layout (header row "key / time signature / tempo", chords above the digits, lyrics below), which suits rule-based layout parsing and can also serve as a style reference for the synthetic data; but there is a large light-gray logo watermark overlaid on the score.
- Mid-piece time signature changes (4/4 ↔ 2/4 ↔ 12/8 ↔ 3/4), augmented notes with extension lines (`-·`), repeat signs `|: :|`, segno and `To ⊕` (D.S. / Coda), triplets and tuplets, and bracketed alternative notes.
- Multiple voices: 〈小酒窩 / "Little Tavern"〉 has male and female melody lines within the same system, with lyrics labeled `男:`, `女:`, `合:` (M:, F:, Both:).

### 4.4 Music-Theory Grammar Checker (music21)
OCR output is validated as post-processing; items that fail are marked low-confidence:
- **Duration check**: the sum of beats in each measure must equal the time signature (upbeats and the final measure are handled as exceptions; supports mid-piece time signature changes such as 4/4 ↔ 2/4 ↔ 12/8).
- **Abrupt pitch check**: a note differing from its neighbor by ≥ 2 octaves suggests a stain was mistaken for an octave dot.
- **Structure check**: measure count, whether repeat signs are paired, whether segno and `To ⊕` are paired, and whether key signatures and time signatures are consistent throughout.

### 4.5 Output
- Staff notation: MusicXML.
- Numbered notation: numbered-notation JSON → converter → MusicXML.
- Every note carries `confidence` and `bbox`, stored in internal metadata.

---

## 5. System Architecture and Data Model

### 5.1 Local Architecture
```
┌────────────── Frontend (React + Vite + TypeScript) ──────────────┐
│ ScoreViewer(SVG/DOM)  AnnotationLayer(ID-anchored)  CorrectionUI │
│ Player(MIDI)  LyricsEditor  Toolbar(transpose/key/range)         │
└────────────────────────────┬─────────────────────────────────────┘
                             │ REST (127.0.0.1)
┌────────────────────────────▼─────────────────────────────────────┐
│                 Backend (Python + FastAPI)                       │
├───────────────┬────────────────────────┬─────────────────────────┤
│ Image         │ Music-theory check     │ SQLite + data/          │
│ preprocessing │ (music21)              │ (Score, Annotation,     │
│ Staff OMR     │ Numbered ML pipeline   │  files)                 │
└───────────────┴────────────────────────┴─────────────────────────┘
```

### 5.2 Numbered-notation symbol mapping
**Supported in the first version**

| Numbered notation | Meaning | Internal representation |
|------|------|----------|
| `1`–`7` | Scale degree | `degree: 1..7` |
| `0` | Rest | `rest: true` |
| Dot above / below the digit | Higher / lower octave | `octave: ±1, ±2…` |
| Horizontal line below the digit | Eighth / sixteenth note | `duration: 0.5, 0.25` |
| `-` to the right of the digit | Extends by one beat | duration accumulates |
| `·` to the right of the digit | Augmentation dot | `dots: 1` |
| `#` / `b` | Sharp / flat | `accidental` |
| `1=C`, `4/4` | Key signature, time signature | `key`, `time` |
| `\|` `\|\|` | Barline, final barline | `barline` |
| Slur / tie line | tie / slur | `tie` / `slur` |
| Chord in a box (C, Bm7, E7…) | Chord symbol | `chord` (bound to a note ID) |
| `(1)` `(2)` lyric lines | Multiple lyric verses | `lyrics[verse]` |
| `♩=72`, `rit.` | Tempo markings | `tempo`, `ritardando` |
| Rehearsal mark A, D | Section label | `rehearsalMark` |

**Second batch (common in the samples; handled within Phase 3's numbered-notation work)**: repeat signs `|: :|`, first / second endings, segno and `To ⊕` (D.S. / Coda), mid-piece time signature changes, triplets and tuplets, two voices (male / female / both), bracketed alternative notes, advanced chord notations (maj7(#11), 7(sus4), add9, slash chords, bracketed alternative chords, N.C.).

**Later extensions**: D.C., grace notes, ornaments, syncopation.

### 5.3 Numbered-notation text format (internal DSL)
```
1=C 4/4
| 1 1 5 5 | 6 6 5 - | 4 4 3 3 | 2 2 1 - |
lyric: 一 閃 一 閃 亮 晶 晶 | ...
```
The syntax details are finalized during the Spike phase and then written into `docs/numbered-dsl.md`.

### 5.4 Numbered-notation JSON (intermediate product)
```json
{
  "page": 1,
  "measure": 1,
  "notes": [
    {
      "id": "n_01",
      "degree": 1,
      "octave": 1,
      "duration": 0.5,
      "confidence": 0.93,
      "bbox": [10, 20, 30, 40]
    }
  ]
}
```
`bbox` is in pixel coordinates of the post-preprocessed image, used by the correction UI to draw red boxes.

### 5.5 Annotation JSON
```json
{
  "id": "ann_001",
  "scoreId": "score_123",
  "type": "text | highlight | fingering | dynamic | drawing",
  "anchor": { "measureId": "m12", "noteId": "n_01", "offset": { "x": 0, "y": -20 } },
  "content": "Watch the high note",
  "style": { "color": "#e53935" }
}
```

### 5.6 Lyrics
- Internally uses MusicXML `<lyric>` (`syllabic`: single / begin / middle / end), supporting multiple verses.
- Chinese defaults to one syllable per character; one character mapped to multiple notes uses `_` to continue.
- When lyrics come from OCR of the original image, they are mapped to the notes above by the X coordinate of each character bbox.

### 5.7 Score Data Structure
```
Score
├── sourceFiles[]      # originally uploaded files
├── ocrRaw             # raw OCR output (read-only, includes bbox / confidence)
├── preprocessedImages[]  # post-preprocessed images (used by the correction UI)
├── corrected          # corrected MusicXML
├── viewSettings       # transposition, target key, view, accidental preference
├── annotations[]
└── metadata           # title, composer, tempo, timestamps
```
There is no `userId` anywhere.

---

## 6. Frontend Design

- **Staff notation**: Verovio (WASM) outputs SVG, and every note has a stable ID. Alternative: OSMD.
- **Numbered notation**: custom DOM / SVG reading the internal score model directly.
- **Control panel**: transposition (target key or ±semitones, with a sharp / flat preference), key signature changes, view switching, playback (tempo, metronome, A-B loop), range suggestions.
- **Annotation layer**: overlaid on the score, positioned via note ID through the §2.5 adapter.
- **Lyrics editor**: click a note to type; paste a whole line to auto-align, then fine-tune.
- **Correction UI**: original image on the left (zoomable), recognition result on the right; click a note → bbox drawn on the original image; low-confidence items can "jump to the next".

---

## 7. API Draft (local, no authentication)

All routes are mounted under the version prefix `/api/v1` ([DEV-API-03](docs/dev/api-contract.md)).
The contract is generated from the FastAPI app into `contracts/backend/openapi.json` and from
there into the frontend's TypeScript types — the table below is the intent, not the source of truth.

| Method | Path | Description |
|--------|------|------|
| GET | `/api/v1/scores` | Score library list (search, tags) |
| POST | `/api/v1/scores/upload` | Upload images / PDF, returns `jobId` |
| POST | `/api/v1/scores/import` | Import MusicXML / MIDI |
| GET | `/api/v1/jobs/{jobId}` | Query recognition progress |
| GET | `/api/v1/scores/{id}` | Fetch MusicXML and metadata |
| PUT | `/api/v1/scores/{id}` | Save the corrected version |
| PUT | `/api/v1/scores/{id}/view` | Save display settings |
| PUT | `/api/v1/scores/{id}/title` | Rename the score |
| GET | `/api/v1/scores/{id}/source` | The file the score was uploaded from |
| GET | `/api/v1/scores/{id}/pages/{page}` | One prepared page, as the correction interface shows it |
| POST | `/api/v1/scores/{id}/transpose` | Transpose |
| GET | `/api/v1/scores/{id}/ocr` | Fetch raw OCR results (bbox, confidence, warnings) |
| GET | `/api/v1/scores/{id}/range-suggestion` | Return a suggested key for the given range |
| GET/POST/PUT/DELETE | `/api/v1/scores/{id}/annotations` | Annotation CRUD |
| PUT | `/api/v1/scores/{id}/lyrics` | Update lyrics |
| POST | `/api/v1/scores/{id}/export` | Export |

---

## 8. Technology Choices

| Area | Choice | Notes |
|------|------|------|
| Frontend | React + Vite + TypeScript | Strict mode; types generated from the OpenAPI spec |
| UI components | MUI + Emotion | The theme is the single source of tokens |
| Staff rendering | Verovio (WASM) | Provides note IDs |
| Playback | Tone.js + MIDI | The SoundFont must be bundled locally (offline) |
| Backend | Python + FastAPI | Single machine; background jobs run outside the request |
| Packaging | uv, one root `pyproject.toml` | The backend and the ML pipeline share the lock file |
| Containers | Docker Compose, `linux/arm64` | Both the Mac mini and the DGX Spark are ARM64; the API binds to `127.0.0.1` |
| Staff OMR | homr (chosen) / oemer | Pure Python on ONNX Runtime — no JVM in the image |
| Numbered-notation ML | YOLO (recommended) / CNN classification / CRNN | The geometric assembly logic must be written by hand |
| Synthetic data | GNU LilyPond + the numbered-notation generator | Generates the training set and ground truth |
| Text OCR | PaddleOCR | Lyrics, title; extracts character bboxes |
| Chord handling | music21 (ChordSymbol) or a custom parser | Parses and transposes notations such as maj7(#11), 7(sus4), slash chords; before Phase 2, first test whether the chords in the samples can be parsed |
| Vision LLM (Phase 3 fallback) | Cloud vision model API (opt-in) | Numbered-notation fallback only; API key in `.env`, off by default; result caching and daily caps |
| Music-theory validation | music21 | Beat counts, pitch, structure checks; transposition math (backend) |
| Image processing | OpenCV, page-dewarping tools | Only needed for scanned / photographed inputs |
| Training / inference hardware | Training: DGX Spark (128GB); development and inference: Mac mini (M6, 32GB) | Models are moved between the two machines in a portable format (PyTorch / ONNX); the DGX Spark is ARM64 + CUDA, so confirm compatible PyTorch / Ultralytics versions first |
| PDF handling | PyMuPDF (render images, read text layer and vector paths) / pdf2image | Classify the PDF type on upload; staff PDFs are rendered to images before OMR; only digital numbered-notation PDFs are parsed directly |
| Database / storage | SQLite + local `data/` | |

> The versions, licenses, and maintenance status of each library must be re-confirmed in Phase 0. homr and PyMuPDF are AGPL: the impact is small for local personal use, but if they ever become part of a hosted service they must be re-evaluated.

---

## 9. Project Directory Structure

The tree is governed by [`docs/dev/folder-structure.md`](docs/dev/folder-structure.md); the two
must agree (DEV-STRUCT-05).

```
sheet-music-cat/
├── AGENTS.md                   # the entry point for anyone changing the repository
├── CLAUDE.md
├── PROJECT.md
├── README.md
├── Makefile                    # every dev command; wraps docker/
├── pyproject.toml              # Python dependencies, backend + ml_pipeline (uv)
├── uv.lock
├── contracts/
│   └── backend/openapi.json    # generated from the live app; never hand-edited
├── docker/                     # container images and compose files
│   ├── Dockerfile.backend
│   ├── Dockerfile.frontend
│   ├── compose.yaml
│   ├── .env.example
│   └── nginx/default.conf
├── docs/
│   ├── dev/                    # generic engineering rules
│   ├── project/                # domain knowledge, decisions, overrides
│   ├── specs/                  # dated design specifications
│   ├── numbered-dsl.md
│   └── omr-evaluation.md
├── frontend/
│   ├── package.json
│   ├── pnpm-lock.yaml
│   └── src/
│       ├── api/                 # generated schema.d.ts — never hand-edited
│       ├── components/         # chrome and the icons every page shares
│       ├── contexts/           # score, view mode, practice
│       ├── pages/              # route pages, each in its own folder
│       │   ├── library/        # the score library
│       │   └── score/          # the score page: the score, the player, the tools
│       ├── adapters/           # dual-view coordinate adapter
│       ├── services/           # API client
│       ├── store/              # score state and undo history
│       ├── types/
│       └── utils/
├── backend/
│   ├── app/
│   │   ├── api/v1/              # HTTP routers + their DTOs
│   │   ├── services/            # orchestration
│   │   ├── clients/             # one module per external system (OMR engines, LLM)
│   │   ├── core/                # settings, logging, errors, pure helpers
│   │   ├── db/                  # SQLAlchemy models, session
│   │   ├── ingest/              # PDF → image, preprocessing, multi-page merge
│   │   ├── omr_staff/           # staff engine adapter
│   │   ├── omr_numbered/          # numbered-notation ML recognition and geometric assembly
│   │   ├── convert/             # numbered notation ↔ MusicXML, MusicXML / MIDI import
│   │   ├── grammar/             # music21 music-theory checks
│   │   ├── transpose/
│   │   ├── range/               # range analysis
│   │   ├── export/
│   │   └── jobs/                # background recognition jobs
│   ├── migrations/              # Alembic revisions
│   └── tests/
├── ml_pipeline/                 # for training, not part of the serving runtime
│   ├── synth_data/              # LilyPond + numbered-notation generator synthetic data
│   ├── train/                   # model training scripts
│   └── evaluate/                # accuracy reports
├── models/                      # model weights (git-ignored)
├── data/                        # SQLite and score files (git-ignored)
├── samples/                     # test scores (git-ignored — never committed)
├── tools/
│   ├── musicxml_diff.py         # compare recognition results against ground truth, compute accuracy
│   ├── export_openapi.py        # backend → contracts/backend/openapi.json
│   └── gen_schema.mjs           # openapi.json → frontend/src/api/schema.d.ts
└── .claude/rules/               # path-scoped pointers to the rule files
```

---

## 10. Quality and Acceptance

### 10.1 Evaluation Metrics
- **Note accuracy**: the proportion of notes with both pitch and duration correct.
- **Measure accuracy**: the proportion of fully correct measures.
- **Correction time**: the time needed to fix a score to a usable state.
- Automated comparison via `tools/musicxml_diff.py`, re-run whenever an engine changes or the pipeline is adjusted.

### 10.2 Initial Targets (adjusted after Phase 0)
- Clean printed single-melody staff notation (including digitally native PDFs rendered to images): measure accuracy ≥ 85%
- Piano grand staves: record each engine's failure modes in Phase 0, then set targets; expected accuracy is lower than single melody, compensated by the correction UI
- Digitally native numbered-notation PDFs (if such samples are obtained and parsed directly): measure accuracy ≥ 95%
- Cleanly scanned numbered notation (**validated with real samples, not synthetic data**): measure accuracy ≥ 80%
- Phone photos: not a primary use case, no target set

### 10.3 Tests
- Transposition: 12 keys, sharp / flat preferences, phrases containing accidentals.
- Numbered notation ↔ staff notation: after a round-trip conversion, pitch and duration match — verify the octave baseline in particular.
- Annotation anchoring: nothing is lost after transposition / re-layout.
- Re-OCR: corrected measures are not overwritten.
- Music-theory checker: feed it deliberately broken scores and check that it flags them.

---

## 11. Risks and Countermeasures

| Risk | Countermeasure |
|------|------|
| Dual-view coordinates drift apart | Annotations use only logical note IDs; a single adapter unifies the coordinates of Verovio and the numbered notation DOM |
| Phone photos cause page curvature (not a primary use case) | Add page dewarping and perspective correction later |
| Domain gap between synthetic data and real scores | Mix in real annotated samples; use only real samples for the validation set; continuously convert corrections into new training data |
| No mature open-source numbered-notation solution | Current numbered-notation samples are images, so local ML (Route A) is the main effort; direct parsing applies only to digital numbered-notation PDFs; quantify feasibility in Phase 0 and add samples |
| Too few numbered-notation samples (currently 4, from 2 sources) | Use real samples as the validation set; keep adding numbered notation from different sources and convert corrections into new training data |
| Large watermarks on numbered-notation pages overlap the score | Threshold / color filtering in preprocessing, verified in Phase 0 |
| Vision LLM cost, privacy, and stability (Phase 3 fallback) | Opt-in switch, result caching, daily caps; the music-theory checker + correction UI act as a safety net; not used in Phase 0–2 |
| Low resolution, watermarks, and handwriting-style fonts reduce OMR accuracy | Included in the Phase 0 stress test; add image upscaling / watermark removal preprocessing if needed |
| Errors in relative / fixed-do conversion | Fix `1 = C4`; transposition rewrites `<pitch>` and `<key>`; `<transpose>` is limited to instrument transposition |
| Lyrics misaligned | Align by the X coordinate of PaddleOCR character bboxes, not simply by order |
| Wrong enharmonic spelling (F# vs Gb) | Sharp / flat preference option, with the default determined by the target key |
| Piano grand staves (4 samples, and also my practice instrument) | The data model and display support multiple staves and voices from the start; OMR accuracy is expected to be lower (e.g. the dense sixteenth notes in Canon), compensated by the correction UI, and MusicXML / MIDI import is an alternative |
| Incorrect handling of transposing instruments (E♭ Alto Sax, guitar octave notation) | Distinguish "sounding pitch" from "written pitch" in the display; validate the `<transpose>` settings with parts whose answers are known |
| Missing models or sound sources in the offline environment | Download model weights and SoundFonts in advance and place them in `models/` and the project assets |
| Environment differences between machines (DGX Spark is ARM64 + CUDA, Mac is Apple Silicon) | Export models in a portable format; verify that inference results match on both sides |
| Data loss | Periodically copy `data/`; raw OCR results and uploaded files are never overwritten |
| Score copyright | Personal use only; uploaded scores are never redistributed publicly |

---

## 12. Decision Log and Open Questions

### Confirmed
- Numbered notation sources: primarily printed PDFs (phone photos are not a primary use case).
- Hardware: Mac mini (M6, 32GB) and DGX Spark (128GB) are available, with sufficient training and inference resources.
- Vision LLM: not used in Phase 0–2; if local numbered-notation recognition proves too difficult, it becomes the first-line fallback in Phase 3 (opt-in, go / no-go criteria in §4.3).
- Use case: my own practice. The practice features (F8) come first, and performance mode (F15) is on hold.
- Practice instruments: Alto Sax (E♭), piano, guitar, flute.
- Numbered notation type: pop charts / sing-and-play teaching material, downloaded as images from poppiano.org and the Hong Kong numbered notation classroom (EasyPiano.hk); includes chords, multiple lyric verses, section labels, and tempo changes, and the EasyPiano.hk samples additionally include mid-piece time signature changes, repeats and D.S./Coda, male/female two-voice parts, and advanced chords.
- Score types: 4 numbered notation, 4 single-melody staff, 4 piano grand staves (piano is a practice instrument, no longer treated as experimental).
- PDF types (initial): of 3 PDFs, 2 are digitally native staff notation and 1 is pure image; all numbered notation are images, with no digital PDF samples.

### Open Questions
1. How will guitar be used: only chord strumming / singing (needing chord diagrams and capo suggestions), or also melody scores or TAB? This determines whether chord diagrams and TAB go into Phase 4.
2. If OMR performs poorly on piano scores (e.g. the dense sixteenth notes in Canon), would you accept "manual correction via the correction UI as the main workflow", or would you rather import MusicXML / MIDI directly from sources such as MuseScore?

---

## Appendix: Items Excluded Because of "Personal Use Only"
User accounts and login, permission management, terms of service and privacy policy, API rate limiting, playlist share links, PostgreSQL / S3 / Celery, multi-language UI, cloud deployment and CI/CD.

Also: the Vision LLM is not used in Phase 0–2 and is listed as the fallback for Phase 3 numbered-notation recognition (see §4.3 Route D); its use for annotation / ground-truth comparison will be evaluated later.

---

## Appendix B: Sample Inventory (Phase 0 initial results)

| # | Sample | Type | File characteristics | Processing route / notes |
|---|------|------|----------|----------------|
| 1 | 追 (Chase) (poppiano.org) | Numbered notation, pop chart, with chord boxes and 2 lyric verses | Low-resolution image with a website watermark and side text | Numbered-notation ML (Route A). Must support chords, multiple lyric verses, section labels, tempo changes, double underlines, and sharps; the header info box contains tempo, range, male key B♭ / female key F |
| 2 | Can't Help Falling in Love | Single-melody staff + chords (SOLO section) | Image; handwriting-style typesetting font; 3 sharps | Staff OMR; the font deviates from standard typesetting, included in the stress test |
| 3 | 天空之城 (Castle in the Sky), C major simplest version | Piano grand staff | Clean image; includes fingering, slurs, accidentals | Experimental (grand staff) |
| 4 | 天空之城 (Castle in the Sky) (學鋼琴的福貓) | Piano grand staff | Small low-resolution image; includes pedal markings | Experimental; low-resolution stress test |
| 5 | Pachelbel's Canon | Piano grand staff | Clean image; includes dynamics, rehearsal marks, sixteenth notes | Experimental |
| 6 | 童話 (Fairy Tale).pdf | E♭ Alto Sax part, single melody | Digitally native: has a text layer (music font) and 879 vector paths, no embedded images; exported from iOS | Render to image then OMR; title / tempo rely on visual OCR |
| 7 | First Love (Hikaru Utada).pdf | Alto Sax part, single melody | Digitally native: Maestro music font and 332 vector paths; the Chinese title text layer is garbled | Same as above |
| 8 | My Heart Will Go On in E♭ (Titanic).pdf | E♭ part, single melody | Pure image PDF: a single 2550×3300 PNG, no text layer, no vector paths | Image OMR |
| 9 | 只是太愛你 (poppiano.org) | Piano grand staff + chords + lyrics (lyrics sit between the two staves) | Clean image; includes 8va, repeat signs, dynamics, and a mid-piece change of the left-hand clef | Piano grand staff OMR; unusual lyric placement, included in the stress test |
| 10 | 李香蘭 (Li Xianglan) (EasyPiano.hk) | Numbered notation, key of C, mixing 4/4 and 2/4, ♩=77–79 | Image; a large light-gray logo watermark overlaid on the score; advanced chords (maj7(#11), 7(sus4), add9…), 2 lyric verses, repeat signs, segno and `To ⊕` | Numbered-notation ML, or the Vision LLM fallback; consistent layout rules |
| 11 | 新不了情 (EasyPiano.hk) | Numbered notation, key of G, mixing 12/8, 4/4, and 3/4 | Same as above; plus mid-piece time signature changes, augmented notes with extension lines (`-·`), triplets and tuplets, bracketed alternative notes and alternative chords, N.C. | The hardest numbered notation sample, used to test go / no-go |
| 12 | 小酒窩 (Little Tavern) (EasyPiano.hk) | Numbered notation, key of E♭, mixing 4/4 and 2/4, ♩=95, male / female two voices | Male and female melody lines within the same system, lyrics labeled `男:` `女:` `合:` (M: F: Both:); bracketed alternative melody and `Ha…` | Multi-voice numbered notation; validates the data model's multi-voice support |

**Observations and conclusions**
- Only 2 of the 12 are digitally native, the rest are images: **image recognition is the main pipeline**, and the earlier assumption that "direct parsing of digital PDFs is the preferred option" has been downgraded.
- The text layer of digitally native staff PDFs consists of music-font characters and cannot be read as plain text; direct parsing would require a mapping table per font, and the payoff is worse than rendering and running OMR, so it is listed as a later optimization.
- The existing 4 numbered-notation samples (2 sources) are all website-downloaded images, making numbered-notation recognition the Phase 3 focus. The three EasyPiano.hk files share a consistent layout, which helps rule-based parsing and synthetic data design; but their difficulty is clearly higher than 〈追〉 (mid-piece time signature changes, repeats and D.S./Coda, male/female two-voice parts, advanced chords), and the large light-gray logo watermark must be filtered out first.
- The 3 E♭ parts (Alto Sax) require the same song to switch between "sounding pitch" and "E♭ written pitch"; guitar is written one octave above sounding pitch. Therefore F14 is pulled forward to Phase 2.
- The 4 piano grand staves (also my practice instrument): the data model and display support multiple staves from the start; OMR accuracy is expected to be lower, so first observe each engine's failure modes.
