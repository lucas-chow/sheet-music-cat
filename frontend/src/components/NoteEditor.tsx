/** Editing one note: its pitch, its duration and its dots. */

import { Box, MenuItem, Stack, TextField, Typography } from "@mui/material";
import { useState } from "react";

import { deleteNote, updateNote } from "../services/api";

interface Props {
  scoreId: string;
  noteId: string | null;
  onChanged: () => void;
}

const STEPS = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"];
const DURATIONS = [
  { value: 4, label: "whole" },
  { value: 2, label: "half" },
  { value: 1, label: "quarter" },
  { value: 0.5, label: "eighth" },
  { value: 0.25, label: "sixteenth" },
];

/** The note editor. */
export function NoteEditor({ scoreId, noteId, onChanged }: Props) {
  const [step, setStep] = useState("C");
  const [octave, setOctave] = useState(4);
  const [duration, setDuration] = useState(1);
  const [dots, setDots] = useState(0);
  const [error, setError] = useState<string | null>(null);

  const selected = noteId;
  if (!selected) {
    return (
      <Typography variant="body2">
        Pick a note in the correction view to edit it.
      </Typography>
    );
  }

  const save = async () => {
    setError(null);
    try {
      await updateNote(scoreId, selected, {
        step,
        octave,
        duration,
        dots,
        alter: step.includes("#") ? 1 : 0,
      });
      onChanged();
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : String(reason));
    }
  };

  const remove = async () => {
    setError(null);
    try {
      await deleteNote(scoreId, selected);
      onChanged();
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : String(reason));
    }
  };

  return (
    <Box data-testid="note-editor">
      <Typography variant="subtitle2">{selected}</Typography>
      <Stack spacing={1} sx={{ maxWidth: 220, mt: 1 }}>
        <TextField
          select
          size="small"
          label="Pitch"
          value={step}
          onChange={(event) => setStep(event.target.value)}
        >
          {STEPS.map((entry) => (
            <MenuItem key={entry} value={entry}>
              {entry}
            </MenuItem>
          ))}
        </TextField>
        <TextField
          size="small"
          label="Octave"
          type="number"
          slotProps={{ htmlInput: { min: 0, max: 9 } }}
          value={octave}
          onChange={(event) => setOctave(Number(event.target.value))}
        />
        <TextField
          select
          size="small"
          label="Duration"
          value={duration}
          onChange={(event) => setDuration(Number(event.target.value))}
        >
          {DURATIONS.map((entry) => (
            <MenuItem key={entry.value} value={entry.value}>
              {entry.label}
            </MenuItem>
          ))}
        </TextField>
        <TextField
          size="small"
          label="Dots"
          type="number"
          slotProps={{ htmlInput: { min: 0, max: 3 } }}
          value={dots}
          onChange={(event) => setDots(Number(event.target.value))}
        />
        <Stack direction="row" spacing={1}>
          <button type="button" onClick={() => void save()}>
            Save
          </button>
          <button type="button" onClick={() => void remove()}>
            Delete
          </button>
        </Stack>
        {error && <Typography variant="body2">{error}</Typography>}
      </Stack>
    </Box>
  );
}
