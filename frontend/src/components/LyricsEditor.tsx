/** The lyrics editor: the lines of every verse, bound to the notes. */

import { Button, Stack, TextField, Typography } from "@mui/material";

import type { LyricOut } from "../api/schema";

interface Props {
  lyrics: LyricOut[];
  onChange: (lyrics: LyricOut[]) => void;
  onSave: () => void;
}

/**
 * The lyrics of a score.
 *
 * A line is bound to the note it belongs to; the text is never translated —
 * it is the lyric as it was recognised (DEV-UI-17).
 */
export function LyricsEditor({ lyrics, onChange, onSave }: Props) {
  function change(index: number, text: string) {
    onChange(
      lyrics.map((line, position) => (position === index ? { ...line, text } : line)),
    );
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
