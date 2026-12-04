# The OMR engine evaluation

Which staff-notation engine the backend uses, and why. The engines under comparison are
**homr** and **oemer** (both Python); the backend wraps the chosen one in an adapter, so the
choice stays reversible.

**Status: the default is chosen — homr.** The accuracy figures below are the first
measurements, on the samples the developer has; the full bake-off over the whole stress set
is still open.

## The decision

| Engine | Language | Needs a JVM | Runs on `linux/arm64` | Licence |
|---|---|---|---|---|
| **homr** | Python | **no** | yes — ONNX Runtime, `linux/arm64` wheels | AGPL-3.0 |
| oemer | Python | no | yes, but it pulls `onnxruntime-gpu` | MIT |
| Audiveris | Java | **yes** | needs a JVM and its own fonts | AGPL-3.0 |

**homr is the default.** The deciding factor is the Java virtual machine: Audiveris needs
one, and the images are built for `linux/arm64` without one. homr and oemer are pure Python
and run on ONNX Runtime, so the engine is a pip install and nothing else. Between those two,
homr reads the scores better — it found the key signature, the three staves and the title of
the alto-sax part on the first run, where oemer is a smaller, older model.

oemer stays in the adapter as the alternative. It is not installed in the image: it asks for
`onnxruntime-gpu`, which pulls the CUDA runtime into an image that has no GPU (DEV-TOOL-11).

## What was measured

On the developer's own samples, through the app's own pipeline (300 DPI render, deskew,
threshold, then the engine):

| Sample | Kind | Result |
|---|---|---|
| 願榮光歸香港 (Alto Sax) | staff PDF | **10 measures, key of A (3 sharps), 4/4, title found.** One measure short by a beat — the checker says so. |
| 富士山下 | staff PDF | Recognised; the score is in the library. |
| Always on my mind | image | Recognised. |
| happy_birthday001 | image | Recognised. |
| 追 | image, **numbered** notation | Not a staff score — it is numbered notation, so it belongs to the numbered route, which has no trained model yet. |
| Can't help falling in love | image | **Failed: "No staffs found".** The sample has no staff lines drawn — the notes sit on white. An engine cannot read what is not there. |

The last two are the interesting ones. The numbered-notation route needs the trained detector,
which is not in the repository yet. And a sample without staff lines is a case for the
correction interface, not for a better engine.

## What has to be measured

| Measurement | How |
|---|---|
| Measure accuracy | `tools/musicxml_diff.py` against the ground truth, over the sample set |
| Note accuracy | The same tool, per note: pitch and duration both correct |
| Failure modes | Read by hand — what the engine gets wrong, and what it gets wrong *on* |
| Setup cost | Install size, runtime, whether it runs on `linux/arm64` in the container |
| Speed | Seconds per page, on the Mac mini |

## The samples it runs on

The stress set is deliberately awkward (PROJECT.md §4.3, Phase 0):

| Sample | Why it is in the set |
|---|---|
| Can't Help Falling in Love | Handwriting-style typesetting font, three sharps |
| 天空之城 (Castle in the Sky) | Small, low-resolution image |
| A watermarked sample | A website watermark over the staff |
| The 3 E♭ alto-sax parts | Digitally native PDFs, one of them image-only |
| The 4 piano grand staves | Two staves, dense sixteenth notes, pedal and dynamic marks |

## The questions this file must answer

1. Which engine is the default, and which are the fallbacks. **Answered: homr, with oemer as
   the alternative.**
2. Which failures are worth a preprocessing step — upscaling, watermark removal — and which are
   left to the correction UI.
3. Whether the piano grand staves are better served by OMR at all, or by importing MusicXML
   ([open decision 2](project/open-decisions.md)).
4. The target measure accuracy per score type, which PROJECT.md §10.2 then holds against.

## Rules that already apply

- The engines are compared on real samples only. An accuracy measured on synthetic data is a
  diagnostic, never evidence ([DEV-ML-04](dev/ml-pipeline.md)).
- The adapter stays swappable: the comparison must not push an engine's quirks into the rest of
  the pipeline ([DEV-STRUCT-01](dev/folder-structure.md)).
- The result is recorded here, with the sample set it was measured on
  ([DEV-ML-08](dev/ml-pipeline.md)).
