/** Editing one note: its pitch, its duration and its dots. */

import { Alert, Button, MenuItem, Stack, TextField, Typography } from "@mui/material";
import { useState } from "react";

import { useI18n } from "../../contexts/I18nContext";
import { deleteNote, updateNote } from "../../services/api";

interface Props {
  scoreId: string;
  noteId: string | null;
  onChanged: () => void;
}

/** The pitches a note can have. */
const STEPS = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"];

/** The durations a note can have, and what they are called. */
const DURATIONS = [
  { value: 4, label: "𝅝" },
  { value: 2, label: "𝅗𝅥" },
  { value: 1, label: "♩" },
  { value: 0.5, label: "♪" },
  { value: 0.25, label: "𝅘𝅥𝅯" },
];

/** The note editor. */
export function NoteEditor({ scoreId, noteId, onChanged }: Props) {
  const { t } = useI18n();
  const [step, setStep] = useState("C");
  const [octave, setOctave] = useState(4);
  const [duration, setDuration] = useState(1);
  const [dots, setDots] = useState(0);
  const [error, setError] = useState<string | null>(null);

  if (!noteId) {
    return (
      <Typography variant="body2" color="text.secondary">
        {t("notes.pick")}
      </Typography>
    );
  }
  const selected = noteId;

  async function save() {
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
  }

  async function remove() {
    setError(null);
    try {
      await deleteNote(scoreId, selected);
      onChanged();
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : String(reason));
    }
  }

  return (
    <Stack spacing={1.5}>
      <Typography variant="subtitle2" color="text.secondary">
        {noteId}
      </Typography>
      <TextField
        select
        size="small"
        label={t("notes.pitch")}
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
        type="number"
        label={t("notes.octave")}
        value={octave}
        onChange={(event) => setOctave(Number(event.target.value))}
        slotProps={{ htmlInput: { min: 0, max: 9 } }}
      />
      <TextField
        select
        size="small"
        label={t("notes.duration")}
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
        type="number"
        label={t("notes.dots")}
        value={dots}
        onChange={(event) => setDots(Number(event.target.value))}
        slotProps={{ htmlInput: { min: 0, max: 3 } }}
      />
      <Stack direction="row" spacing={1}>
        <Button size="small" variant="contained" onClick={() => void save()}>
          {t("notes.save")}
        </Button>
        <Button size="small" color="error" onClick={() => void remove()}>
          {t("notes.delete")}
        </Button>
      </Stack>
      {error && <Alert severity="error">{error}</Alert>}
    </Stack>
  );
}
