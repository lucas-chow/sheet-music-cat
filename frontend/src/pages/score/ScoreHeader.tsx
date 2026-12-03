/**
 * The header of the score page: the title, the facts about the score, and
 * the switch between the notations.
 *
 * The facts are the ones a player needs before they start: the key, the
 * time signature, the tempo and how long the piece is.
 */

import { Box, Chip, Stack, Typography } from "@mui/material";
import type { ReactNode } from "react";

import type { ScoreDetailOut } from "../../api/schema";
import { useI18n } from "../../contexts/I18nContext";
import { keyName } from "../../utils/keys";

interface Props {
  score: ScoreDetailOut;
  /** The fifths count of the key the score is written in. */
  fifths: number;
  /** The time signature of the score. */
  timeSignature: string;
  /** The tempo the player is set to, in beats per minute. */
  tempo: number;
  /** The switch between the notations, on the right of the header. */
  children?: ReactNode;
}

/** The header of the score page. */
export function ScoreHeader({ score, fifths, timeSignature, tempo, children }: Props) {
  const { t } = useI18n();

  return (
    <Box sx={{ px: { xs: 1.5, sm: 2.5 }, pt: { xs: 1.5, sm: 2 }, pb: 1 }}>
      <Stack
        direction="row"
        spacing={2}
        sx={{ alignItems: "flex-start", justifyContent: "space-between", flexWrap: "wrap" }}
      >
        <Box sx={{ minWidth: 0 }}>
          <Typography variant="h1" component="h1" sx={{ fontWeight: 600, lineHeight: 1.15 }}>
            {score.title ?? score.id}
          </Typography>

          <Stack direction="row" spacing={1} sx={{ flexWrap: "wrap", gap: 1, mt: 1.25 }}>
            <Chip
              size="small"
              variant="outlined"
              label={`${t("score.originalKey")} ${keyName(fifths)}`}
            />
            <Chip size="small" variant="outlined" label={timeSignature} />
            <Chip size="small" variant="outlined" label={`♩ = ${tempo}`} />
            <Chip
              size="small"
              variant="outlined"
              label={t("library.measures", { count: score.measure_count })}
            />
          </Stack>
        </Box>

        <Box sx={{ pt: 0.5 }}>{children}</Box>
      </Stack>
    </Box>
  );
}
