/** The practice toolbar: transpose, range, export and playback. */

import { Button, Stack, Typography } from "@mui/material";
import { useState } from "react";

import type { ScoreDetailOut } from "../api/schema";
import { changeScoreKey, fetchSoundingScore, setScoreInstrument, transposeScore } from "../services/api";

interface Props {
  score: ScoreDetailOut;
  onChanged: (score: ScoreDetailOut) => void;
  canUndo: boolean;
  canRedo: boolean;
  onUndo: () => void;
  onRedo: () => void;
  isSaving: boolean;
}

/** The tools that sit above the score. */
export function PracticeToolbar({
  score,
  onChanged,
  canUndo,
  canRedo,
  onUndo,
  onRedo,
  isSaving,
}: Props) {
  const [semitones, setSemitones] = useState(0);
  const [isBusy, setIsBusy] = useState(false);

  async function setInstrument(name: string) {
    setIsBusy(true);
    try {
      const changed = await setScoreInstrument(score.id, name);
      onChanged(changed);
    } finally {
      setIsBusy(false);
    }
  }

  async function showSounding() {
    setIsBusy(true);
    try {
      const sounding = await fetchSoundingScore(score.id, "alto_sax");
      onChanged(sounding);
    } finally {
      setIsBusy(false);
    }
  }

  async function changeKeyBy(fifths: number) {
    setIsBusy(true);
    try {
      const changed = await changeScoreKey(score.id, fifths);
      onChanged(changed);
    } finally {
      setIsBusy(false);
    }
  }

  async function transpose(by: number) {
    setIsBusy(true);
    try {
      const moved = await transposeScore(score.id, semitones + by);
      setSemitones(moved.transposition ?? 0);
      onChanged(moved);
    } finally {
      setIsBusy(false);
    }
  }

  return (
    <Stack
      direction="row"
      spacing={1}
      useFlexGap
      sx={{ alignItems: "center", flexWrap: "wrap" }}
    >
      <Button size="small" disabled={isBusy} onClick={() => void transpose(-1)}>
        Down a semitone
      </Button>
      <Button size="small" disabled={isBusy} onClick={() => void transpose(1)}>
        Up a semitone
      </Button>
      <Typography variant="body2">
        {semitones > 0 ? `+${semitones}` : semitones} semitones
      </Typography>
      <Button
        size="small"
        disabled={isBusy}
        onClick={() => void setInstrument("alto_sax")}
      >
        For alto sax
      </Button>
      <Button
        size="small"
        disabled={isBusy}
        onClick={() => void setInstrument("guitar")}
      >
        For guitar
      </Button>
      <Button
        size="small"
        disabled={isBusy}
        onClick={() => void showSounding()}
      >
        As it sounds
      </Button>
      <Button
        size="small"
        disabled={isBusy}
        onClick={() => void changeKeyBy(2)}
      >
        Sharpen the key
      </Button>
      <Button
        size="small"
        disabled={isBusy}
        onClick={() => void changeKeyBy(-2)}
      >
        Flatten the key
      </Button>
      <Button size="small" disabled={!canUndo || isSaving} onClick={onUndo}>
        Undo
      </Button>
      <Button size="small" disabled={!canRedo || isSaving} onClick={onRedo}>
        Redo
      </Button>
      {isSaving && (
        <Typography variant="body2">Saving…</Typography>
      )}
    </Stack>
  );
}
