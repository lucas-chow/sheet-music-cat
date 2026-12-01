# The OMR engine evaluation

Which staff-notation engine the backend uses, and why. The engines under comparison are
**Audiveris** (Java), **oemer** and **homr** (Python); the backend wraps the chosen one in an
adapter, so the choice is reversible.

**Status: not yet evaluated.** The bake-off runs in Phase 0 (PROJECT.md §4.2) and the results
are recorded here.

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

1. Which engine is the default, and which are the fallbacks.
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
