/**
 * The instrument panel: which instrument the score is written for.
 *
 * A transposing instrument reads a different pitch from the page than it
 * sounds, so the choice changes what the player hears (PRJ-MUS-12).
 */

import { Button, Paper, Stack, Typography } from "@mui/material";

import { useI18n } from "../../contexts/I18nContext";

interface Props {
  /** The instrument the score is written for. */
  instrument: string;
  /** The score is playing as it sounds, rather than as it is written. */
  isSounding: boolean;
  /** Write the score for an instrument. */
  onSelect: (instrument: string) => void;
  /** Play the score as it sounds. */
  onPlaySounding: () => void;
}

/** The instruments the project practises on. */
const INSTRUMENTS = [
  { name: "alto_sax", label: "score.instrumentAltoSax" },
  { name: "guitar", label: "score.instrumentGuitar" },
  { name: "flute", label: "score.instrumentFlute" },
  { name: "piano", label: "score.instrumentPiano" },
] as const;

/** The instrument panel. */
export function InstrumentPanel({ instrument, isSounding, onSelect, onPlaySounding }: Props) {
  const { t } = useI18n();

  return (
    <Paper variant="outlined" sx={{ p: 2 }}>
      <Typography variant="subtitle2" sx={{ fontWeight: 600, mb: 1.5 }}>
        {t("score.instrumentFor")}
      </Typography>

      <Stack spacing={0.75}>
        <Button
          size="small"
          variant={isSounding ? "contained" : "outlined"}
          onClick={onPlaySounding}
          sx={{ justifyContent: "flex-start", alignSelf: "flex-start" }}
        >
          {t("score.sounding")}
        </Button>
        {INSTRUMENTS.map((entry) => (
          <Button
            key={entry.name}
            size="small"
            variant={!isSounding && instrument === entry.name ? "contained" : "outlined"}
            onClick={() => onSelect(entry.name)}
            sx={{ justifyContent: "flex-start", alignSelf: "flex-start" }}
          >
            {t(entry.label)}
          </Button>
        ))}
      </Stack>

      <Typography variant="caption" color="text.secondary" sx={{ display: "block", mt: 1.5 }}>
        {t("score.instrumentHint")}
      </Typography>
    </Paper>
  );
}
