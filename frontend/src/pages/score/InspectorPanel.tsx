/**
 * The inspector: the panels that sit beside the score.
 *
 * Each panel is about one thing — the key, the instrument, what is shown —
 * so the user can find the control they want without reading the page.
 */

import { Box, Button, Paper, Stack } from "@mui/material";

import type { ScoreDetailOut } from "../../api/schema";
import { DisplayPanel } from "./DisplayPanel";
import { InstrumentPanel } from "./InstrumentPanel";
import { TransposePanel } from "./TransposePanel";
import { useI18n } from "../../contexts/I18nContext";

interface Props {
  score: ScoreDetailOut;
  /** The fifths count of the key the score is written in. */
  fifths: number;
  /** The instrument the score is written for. */
  instrument: string;
  /** The score is shown as it sounds. */
  isSounding: boolean;
  /** Show the sounding pitch, or the written one. */
  onToggleSounding: (value: boolean) => void;
  /** The chord symbols are shown. */
  hasChords: boolean;
  /** The lyrics are shown. */
  hasLyrics: boolean;
  /** The undo is available. */
  canUndo: boolean;
  /** The redo is available. */
  canRedo: boolean;
  /** The score is being saved. */
  isSaving: boolean;
  /** Move the score by a number of semitones. */
  onTranspose: (semitones: number) => void;
  /** Put the score back in the key it was written in. */
  onResetTransposition: () => void;
  /** Move the score into a key the user picked. */
  onPickKey: (fifths: number) => void;
  /** Write the score for an instrument. */
  onSelectInstrument: (instrument: string) => void;
  /** Show or hide the chord symbols. */
  onToggleChords: (value: boolean) => void;
  /** Show or hide the lyrics. */
  onToggleLyrics: (value: boolean) => void;
  /** Undo the last change. */
  onUndo: () => void;
  /** Redo the last undone change. */
  onRedo: () => void;
}

/** The inspector, beside the score. */
export function InspectorPanel({
  score,
  fifths,
  instrument,
  isSounding,
  onToggleSounding,
  hasChords,
  hasLyrics,
  canUndo,
  canRedo,
  isSaving,
  onTranspose,
  onResetTransposition,
  onPickKey,
  onSelectInstrument,
  onToggleChords,
  onToggleLyrics,
  onUndo,
  onRedo,
}: Props) {
  const { t } = useI18n();

  return (
    <Paper
      variant="outlined"
      sx={{
        width: { xs: "100%", md: 320 },
        flexShrink: 0,
        borderLeft: { md: 1 },
        borderTop: { xs: 1, md: 0 },
        borderRadius: 0,
        display: "flex",
        flexDirection: "column",
        overflowY: "auto",
        p: 2,
        gap: 2,
      }}
    >
      <TransposePanel
        fifths={fifths}
        transposition={score.transposition}
        targetKey={score.target_key}
        onTranspose={onTranspose}
        onReset={onResetTransposition}
        onPickKey={onPickKey}
      />

      <InstrumentPanel
        instrument={instrument}
        isSounding={isSounding}
        onSelect={onSelectInstrument}
        onPlaySounding={() => onToggleSounding(!isSounding)}
      />

      <DisplayPanel
        hasChords={hasChords}
        hasLyrics={hasLyrics}
        onToggleChords={onToggleChords}
        onToggleLyrics={onToggleLyrics}
      />

      <Box>
        <Stack direction="row" spacing={1}>
          <Button size="small" variant="outlined" disabled={!canUndo || isSaving} onClick={onUndo}>
            {t("score.undo")}
          </Button>
          <Button size="small" variant="outlined" disabled={!canRedo || isSaving} onClick={onRedo}>
            {t("score.redo")}
          </Button>
        </Stack>
      </Box>
    </Paper>
  );
}
