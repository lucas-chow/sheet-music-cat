/**
 * The tempo control of the player.
 *
 * The tempo is in beats per minute, and the percentage beside it is the
 * share of the piece's own tempo — so the user can go back to the speed
 * the score was written at.
 */

import { IconButton, Stack, Typography } from "@mui/material";

import { useI18n } from "../../contexts/I18nContext";

interface Props {
  /** The tempo, in beats per minute. */
  bpm: number;
  /** The tempo the score is written at. */
  writtenBpm: number;
  /** The tempo changed. */
  onChange: (bpm: number) => void;
}

/** The slowest and the fastest the tempo goes. */
const MINIMUM_BPM = 30;
const MAXIMUM_BPM = 240;

/** The tempo control of the player. */
export function TempoControl({ bpm, writtenBpm, onChange }: Props) {
  const { t } = useI18n();

  return (
    <Stack direction="row" spacing={1} sx={{ alignItems: "center" }}>
      <Typography variant="body2" color="text.secondary">
        {t("player.tempo")}
      </Typography>
      <IconButton
        size="small"
        onClick={() => onChange(Math.max(MINIMUM_BPM, bpm - 5))}
        aria-label={t("player.slower")}
      >
        −
      </IconButton>
      <Typography variant="body2" sx={{ minWidth: "5.5rem", textAlign: "center" }}>
        {bpm} BPM · {Math.round((bpm / writtenBpm) * 100)}%
      </Typography>
      <IconButton
        size="small"
        onClick={() => onChange(Math.min(MAXIMUM_BPM, bpm + 5))}
        aria-label={t("player.faster")}
      >
        +
      </IconButton>
    </Stack>
  );
}
