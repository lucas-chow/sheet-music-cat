# The numbered-notation text format

The DSL the Vision LLM fallback and the internal pipeline speak: a line of numbered musical
notation as text, so it can be checked, diffed and searched before it becomes MusicXML.

**Status: specified.** The parser and the writer live in `backend/app/convert/dsl.py`; the
parser is what the Vision LLM fallback answers with, and the grammar checker reads the result
before it becomes MusicXML.

## The format

```
1=C 4/4
| 1 1 5 5 | 6 6 5 - | 4 4 3 3 | 2 2 1 - |
lyric: 一 閃 一 閃 亮 晶 晶 | ...
```

The sketch fixes three things already:

| Part | Meaning |
|---|---|
| The header line | The key signature and the time signature (`1=C 4/4`) |
| The measure line | Measures separated by `|`, digits as scale degrees, `-` for an extension |
| The lyric line | `lyric:` followed by the syllables, aligned to the notes above |

## The symbols

| Written | Means |
|---|---|
| `1`–`7` | the scale degree; `0` is a rest |
| `_` after a digit | one duration underline — an eighth |
| `__` after a digit | two duration underlines — a sixteenth |
| `'` after a digit | a dot above — an octave up |
| `,` after a digit | a dot below — an octave down |
| `~` after a digit | an augmentation dot |
| `-` after a digit | the extension line — one more beat |
| `\|` | a barline; `\|\|` is the final barline |

## The lines

| Line | Holds |
|---|---|
| `1=C 4/4` | the key and the time signature |
| `\| 1 1 5 5 \| 6 6 5 - \|` | the notation, measures separated by the barlines |
| `lyric: 一 閃 一 閃 \| ...` | the lyrics, bound to the notes in the order they were read |

## What is still open

- The chords, the section labels (rehearsal marks) and the tempo changes are written by the
  MusicXML side, not by the text — the fallback does not read them yet.
- The mid-piece time signature changes, the repeat signs, the segno and `To ⊕` are not in the
  text either.
- The bracketed alternative notes and the alternative chords are not in the text.

Every symbol that *is* in the text is parsed, checked and converted; the rest stays on the
MusicXML side, where the grammar checker still sees it.

## Rules that already apply

- The DSL is an internal format. It never crosses the API and it never reaches the frontend
  ([DEV-MOD-07](dev/file-size-and-modularity.md)).
- Every line the DSL produces must be validated by the grammar checker before it is converted to
  MusicXML ([PRJ-MUS-08](project/music-rules.md)).
- The DSL is the Vision LLM's output format, so it must be expressible as plain text — no
  structure that needs a picture to explain.
