# Music rules

Numbered domain rules. They describe what the software must do with music — the parts that are
true regardless of how the code is written. A rule is overridden only through
[`overrides.md`](overrides.md).

---

### PRJ-MUS-01 — MusicXML is the single source of truth

Every input — staff OMR, numbered-notation recognition, MusicXML / MIDI import, manual entry — becomes
MusicXML. Every output — display, transposition, playback, export — is produced from it. No
output path reads the raw recognition result.

### PRJ-MUS-02 — The octave baseline is defined once

A plain `1` in numbered notation means **C4 (middle C)**. The baseline is adjustable in settings, but there
is exactly one definition in the project, and every conversion reads it. A second hard-coded
`1 = C4` is a bug.

### PRJ-MUS-03 — Transposition rewrites pitch, `<transpose>` is for instruments

Transposing a score rewrites each note's `<pitch>` and the `<key>`, handling accidentals and
enharmonic spelling. The `<transpose>` element describes a transposing *instrument* — a written
pitch that differs from a sounding pitch — and is never used to change the key of a piece.

### PRJ-MUS-04 — Numbered notation and staff notation convert without loss

A numbered-notation score converted to MusicXML and back preserves pitch and duration exactly, including
the octave baseline, the augmentation dots and the duration underlines.

### PRJ-MUS-05 — The note ID is the anchor

The note ID is generated once, at import or recognition, written into the MusicXML `id`
attribute, and never changes. Annotations anchor to a measure ID and a note ID — never to a pixel
coordinate — so they survive transposition, re-layout and re-recognition.

### PRJ-MUS-06 — A score keeps three layers

1. The raw OCR result — read-only, with bboxes and confidence scores.
2. The corrected version — the MusicXML the user edits.
3. The display settings — transposition, target key, view, accidental preference; they affect
   display and export only, never the stored score.

No layer overwrites another.

### PRJ-MUS-07 — Every recognised note carries a confidence and a bbox

The bbox is in the coordinate system of the preprocessed image, the same image the correction UI
shows. The original upload's coordinates are never used for the overlay.

### PRJ-MUS-08 — The grammar checker flags what the rules forbid

A measure whose beats do not add up to its time signature, an unmatched repeat sign, a segno
without its coda, a key or time signature that changes without a reason — all of them are
reported, and the offending item is marked low-confidence. A checker that cannot fail is not
shipped.

### PRJ-MUS-09 — Re-recognition preserves corrected work

A new recognition run reuses the stable note IDs to keep the measures the user already corrected.

### PRJ-MUS-10 — Editing is undoable

Undo and redo cover every change to the corrected layer, through a command stack.

### PRJ-MUS-11 — The two notations are two renderings of one score

Switching between the staff view, the numbered-notation view and the side-by-side view re-renders the same
document. It never re-runs recognition and never loads a different score.

### PRJ-MUS-12 — Written pitch and sounding pitch are different things

For an E♭ alto sax the written pitch is a major sixth above the sounding pitch; for guitar it is
an octave above. The interface shows the sounding pitch by default and can show the written
pitch. The distinction is a first-class concept, not a special case in the transposer.

### PRJ-MUS-13 — The exports are MusicXML, PDF, MIDI and PNG

Nothing else is an export format.

### PRJ-MUS-14 — The pipeline is offline by default

No score, image or text leaves the machine unless the Vision LLM fallback is explicitly
switched on in settings. The switch is visible, the key lives outside the repository, and the
daily call cap is enforced in code.
