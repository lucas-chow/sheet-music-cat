# Domain glossary

One name per term. A term has the same name in the code, in the API, in the docs and in the UI.
If a name here is wrong, the glossary is fixed first ([DEV-NAME-03](../dev/naming.md)).

---

## Notations and formats

| Term | Chinese | Code identifier | Note |
|---|---|---|---|
| Staff notation | 五線譜 | `staff` | Five-line staff, rendered as SVG by Verovio |
| Numbered musical notation | 簡譜 | `numbered` | Also called numbered notation. Digits are scale degrees relative to the key signature |
| MusicXML | — | `musicxml` | The single source of truth |
| MIDI | — | `midi` | Interchange and playback |
| OMR | — | `omr` | Optical music recognition for staff notation |
| Relative solfège | 首調唱名 | — | Degrees are relative to the key; the numbered-notation model |
| Absolute pitch | — | — | Real pitches; the MusicXML model |
| Octave baseline | — | `NUMBERED_OCTAVE_BASELINE` | The pitch a plain `1` means: C4 |
| Written pitch | 記譜音高 | — | The pitch on the page |
| Sounding pitch | 實際音高 | — | The pitch that is heard |
| Transposing instrument | 移調樂器 | — | Written pitch differs from sounding pitch (E♭ alto sax, guitar) |

Prose uses the English name, and identifiers and file names use its slug: *numbered musical
notation* → `numbered`, as in `omr_numbered/`, `NumberedNote` and `docs/numbered-dsl.md`. The
slug is a mechanical form of the name, not a second name — a third form is not allowed
([DEV-NAME-03](../dev/naming.md)).

## Score objects

| Term | Code identifier | Example | Note |
|---|---|---|---|
| Score | `score` | — | One uploaded piece of music |
| Measure | `measure` | `m12` | A bar; identified by `measure_id` |
| Note | `note` | `n_01` | Identified by `id`; the ID is stable |
| Degree | `degree` | `1`–`7` | The scale degree, 1-based |
| Octave | `octave` | `±1` | Offset from the octave baseline |
| Duration | `duration` | `0.5` | Fraction of a whole note |
| Augmentation dot | 附點 | `dots` | Count of dots |
| Accidental | 臨時記號 | `accidental` | `#`, `b`, `natural` |
| Rest | 休止符 | `rest` | `true` on a note record |
| Key signature | 調號 | `key` | The fifths count, e.g. `0` for C |
| Time signature | 拍號 | `time` | e.g. `4/4` |
| Barline | 小節線 | `barline` | `single`, `double`, `final` |
| Tie / slur | 連結線 | `tie` / `slur` | |
| Chord | 和弦 | `chord` | Bound to a note ID |
| Lyric verse | 歌詞段 | `lyrics[verse]` | `(1)`, `(2)`, … |
| Tempo | 速度 | `tempo` | BPM plus the note value it refers to |
| Ritardando | — | `ritardando` | |
| Rehearsal mark | 段落標籤 | `rehearsalMark` | e.g. `A`, `D` |
| Octave dot | 八度點 | — | The dot above or below a numbered-notation digit |
| Duration underline | 時值底線 | — | The line under a numbered-notation digit |
| Extension line | 延長線 | — | The `-` after a numbered-notation digit |

## Recognition

| Term | Code identifier | Note |
|---|---|---|
| Confidence | `confidence` | 0–1, per note |
| Bounding box | `bbox` | `[x, y, width, height]` in preprocessed-image pixels |
| Preprocessed image | `preprocessedImage` | What the correction UI shows; bboxes share its coordinates |
| Raw OCR result | `ocrRaw` | Read-only, never overwritten |
| Corrected version | `corrected` | The MusicXML the user edits |
| Display settings | `viewSettings` | Transposition, target key, view, accidental preference |
| Annotation | `annotation` | Anchored to a measure ID and a note ID |
| Job | `job` | One recognition run |
| Stage | `stage` | `ingest`, `recognise`, `assemble`, `validate`, `save` |
| Geometric assembly | — | Turning detected symbols into notes, by position |
| Domain gap | — | The difference between synthetic and real scores |
| Ground truth | — | The generator's input, not a re-read of the rendered image |

## Identifiers

| Thing | Pattern | Example |
|---|---|---|
| Score id | `sco_<uuid>` | `sco_3f1c…` |
| Measure id | `m<index>` | `m12` |
| Note id | `n<index>` | `n_01` |
| Annotation id | `ann_<index>` | `ann_001` |
| Job id | `job_<uuid>` | `job_9a2b…` |
| Model name | `<task>_<version>` | `numbered_detector_v3` |
