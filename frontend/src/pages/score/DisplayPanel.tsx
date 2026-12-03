/**
 * The display panel: what the score shows besides the notes.
 *
 * The chord symbols and the lyrics can each be hidden, so the page can be
 * as bare or as full as the practice needs.
 */

import { Chip, Paper, Stack, Typography } from "@mui/material";

import { useI18n } from "../../contexts/I18nContext";

interface Props {
  /** The chord symbols are shown. */
  hasChords: boolean;
  /** The lyrics are shown. */
  hasLyrics: boolean;
  /** Show or hide the chord symbols. */
  onToggleChords: (value: boolean) => void;
  /** Show or hide the lyrics. */
  onToggleLyrics: (value: boolean) => void;
}

/** The display panel. */
export function DisplayPanel({
  hasChords,
  hasLyrics,
  onToggleChords,
  onToggleLyrics,
}: Props) {
  const { t } = useI18n();

  return (
    <Paper variant="outlined" sx={{ p: 2 }}>
      <Typography variant="subtitle2" sx={{ fontWeight: 600, mb: 1.5 }}>
        {t("score.displayContent")}
      </Typography>
      <Stack direction="row" spacing={1}>
        <Chip
          label={t("score.chords")}
          color={hasChords ? "primary" : "default"}
          variant={hasChords ? "filled" : "outlined"}
          onClick={() => onToggleChords(!hasChords)}
        />
        <Chip
          label={t("score.lyrics")}
          color={hasLyrics ? "primary" : "default"}
          variant={hasLyrics ? "filled" : "outlined"}
          onClick={() => onToggleLyrics(!hasLyrics)}
        />
      </Stack>
    </Paper>
  );
}
