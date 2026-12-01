# The numbered-notation text format

The DSL the Vision LLM fallback and the internal pipeline speak: a line of numbered musical
notation as text, so it can be checked, diffed and searched before it becomes MusicXML.

**Status: not yet specified.** The format is decided during the Spike phase (PROJECT.md §5.3) and
written here when it is fixed. Until then, this file is a placeholder — do not build against it.

## The shape it has to take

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

## What the specification has to settle

- How a dot is written above and below a digit, and how a duration underline is written.
- How chords, section labels (rehearsal marks) and tempo changes are written.
- How multiple lyric verses are written, and how the `男:` / `女:` / `合:` voice labels are written.
- How the mid-piece time signature changes, repeat signs, segno and `To ⊕` are written.
- How the bracketed alternative notes and the alternative chords are written.
- The grammar the checker in `backend/app/grammar/` enforces, and the error it reports.

## Rules that already apply

- The DSL is an internal format. It never crosses the API and it never reaches the frontend
  ([DEV-MOD-07](dev/file-size-and-modularity.md)).
- Every line the DSL produces must be validated by the grammar checker before it is converted to
  MusicXML ([PRJ-MUS-08](project/music-rules.md)).
- The DSL is the Vision LLM's output format, so it must be expressible as plain text — no
  structure that needs a picture to explain.
