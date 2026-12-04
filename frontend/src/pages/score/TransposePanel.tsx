/**
 * The transposition panel: the key the score is written in, and the key it
 * is played in.
 *
 * The two are different things for a transposing instrument — the alto sax
 * reads a C but sounds an E flat — so the panel shows both (PRJ-MUS-12).
 */

import { Box, Button, ButtonGroup, Divider, Paper, Stack, Typography } from "@mui/material";

import { useI18n } from "../../contexts/I18nContext";
import { keyName, TARGET_KEYS } from "../../utils/keys";

interface Props {
  /** The fifths count of the key the score is written in. */
  fifths: number;
  /** The number of semitones the score has been moved by. */
  transposition: number;
  /** The score is playing in this key. */
  targetKey: string | null;
  /** Move the score by a number of semitones. */
  onTranspose: (semitones: number) => void;
  /** Put the score back in the key it was written in. */
  onReset: () => void;
  /** Move the score into a key the user picked. */
  onPickKey: (fifths: number) => void;
}

/** The transposition panel. */
export function TransposePanel({
  fifths,
  transposition,
  targetKey,
  onTranspose,
  onReset,
  onPickKey,
}: Props) {
  const { t } = useI18n();

  return (
    <Paper variant="outlined" sx={{ p: 2 }}>
      <Typography variant="subtitle2" sx={{ fontWeight: 600, mb: 1.5 }}>
        {t("score.transpose")}
      </Typography>

      <Stack direction="row" spacing={1.5} sx={{ alignItems: "center", mb: 1.5 }}>
        <Box>
          <Typography variant="caption" color="text.secondary" sx={{ display: "block" }}>
            {t("score.originalKey")}
          </Typography>
          <Typography variant="h6">{keyName(fifths)}</Typography>
        </Box>
        <Typography variant="body2" color="text.secondary">
          →
        </Typography>
        <Box>
          <Typography variant="caption" color="text.secondary" sx={{ display: "block" }}>
            {t("score.playingKey")}
          </Typography>
          <Typography variant="h6" color="primary.main">
            {targetKey ?? keyName(fifths)}
          </Typography>
          {transposition !== 0 && (
            <Typography variant="caption" color="text.secondary">
              {transposition > 0 ? `+${transposition}` : transposition} semitones
            </Typography>
          )}
        </Box>
      </Stack>

      <ButtonGroup size="small" fullWidth>
        <Button onClick={() => onTranspose(-1)}>{t("score.transposeDown")}</Button>
        <Button onClick={() => onTranspose(1)}>{t("score.transposeUp")}</Button>
        <Button onClick={onReset} disabled={transposition === 0}>
          {t("score.transposeReset")}
        </Button>
      </ButtonGroup>

      <Divider sx={{ my: 1.5 }} />

      <Typography variant="caption" color="text.secondary" sx={{ display: "block", mb: 1 }}>
        {t("score.pickTargetKey")}
      </Typography>
      <Box sx={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 0.75 }}>
        {TARGET_KEYS.map((key) => (
          <Button
            key={key.fifths}
            size="small"
            variant={key.name === (targetKey ?? keyName(fifths)) ? "contained" : "outlined"}
            onClick={() => onPickKey(key.fifths)}
            sx={{ minWidth: 0, px: 0.5 }}
          >
            {key.name}
          </Button>
        ))}
      </Box>
    </Paper>
  );
}
