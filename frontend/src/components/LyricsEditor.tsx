/** The lyrics editor: the lines of every verse, bound to the notes. */

import { Button, MenuItem, Stack, TextField, Typography } from "@mui/material";

import type { LyricOut } from "../api/schema";

interface Props {
  lyrics: LyricOut[];
  /** The notes the user can pick, when they click one in the score. */
  noteIds: string[];
  onChange: (lyrics: LyricOut[]) => void;
  onSave: () => void;
}

/**
 * The lyrics of a score.
 *
 * A line is bound to the note it belongs to; the text is never translated —
 * it is the lyric as it was recognised (DEV-UI-17).
 */
export function LyricsEditor({ lyrics, noteIds, onChange, onSave }: Props) {
  function change(index: number, text: string) {
    onChange(
      lyrics.map((line, position) => (position === index ? { ...line, text } : line)),
    );
  }

  function bindToNote(noteId: string) {
    onChange([
      ...lyrics,
      { id: `new-${noteId}-${lyrics.length}`, verse: 1, note_id: noteId, text: "", position: lyrics.length },
    ]);
  }

  function addVerse() {
    const verse = lyrics.reduce((highest, line) => Math.max(highest, line.verse), 0) + 1;
    onChange([
      ...lyrics,
      { id: `new-${verse}`, verse, note_id: null, text: "", position: 0 },
    ]);
  }

  return (
    <Stack spacing={2}>
      {lyrics.length === 0 && <Typography variant="body2">No lyrics yet.</Typography>}
      {lyrics.map((line, index) => (
        <TextField
          key={`${line.verse}-${line.id}`}
          size="small"
          label={`Verse ${line.verse}`}
          value={line.text}
          onChange={(event) => change(index, event.target.value)}
        />
      ))}
      <Stack direction="row" spacing={1}>
        <TextField
          select
          size="small"
          label="Bind to a note"
          value=""
          onChange={(event) => bindToNote(event.target.value)}
          sx={{ minWidth: 220 }}
        >
          {noteIds.map((noteId) => (
            <MenuItem key={noteId} value={noteId}>
              {noteId}
            </MenuItem>
          ))}
        </TextField>
        <Button size="small" onClick={addVerse}>
          Add a verse
        </Button>
        <Button size="small" variant="contained" onClick={onSave}>
          Save the lyrics
        </Button>
      </Stack>
    </Stack>
  );
}
