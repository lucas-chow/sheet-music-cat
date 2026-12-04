/**
 * The header of the score page: the title, the facts about the score, and
 * the switch between the notations.
 *
 * The facts are the ones a player needs before they start: the key, the
 * time signature, the tempo and how long the piece is.
 *
 * The title can be changed: the name of a recognised score is whatever the
 * file was called, and the user knows what the piece is really called.
 */

import { Box, Chip, IconButton, Stack, TextField, Typography } from "@mui/material";
import { useState, type ReactNode } from "react";

import type { ScoreDetailOut } from "../../api/schema";
import { AnnotateIcon } from "../../components/icons";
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
  /** The score was renamed. */
  onRename?: (title: string) => void;
  /** The switch between the notations, on the right of the header. */
  children?: ReactNode;
}

/** The header of the score page. */
export function ScoreHeader({
  score,
  fifths,
  timeSignature,
  tempo,
  onRename,
  children,
}: Props) {
  const { t } = useI18n();
  const [editing, setEditing] = useState(false);
  // The draft is the name the user is typing; it starts as the name the
  // score has, and it is only read while the field is open.
  const [draft, setDraft] = useState<string | null>(null);

  const name = score.title ?? score.id;
  const typed = draft ?? name;

  function save() {
    setEditing(false);
    const wanted = typed.trim();
    setDraft(null);
    if (wanted && wanted !== score.title) {
      onRename?.(wanted);
    }
  }

  return (
    <Box sx={{ px: { xs: 1.5, sm: 2.5 }, pt: { xs: 1.5, sm: 2 }, pb: 1 }}>
      <Stack
        direction="row"
        spacing={2}
        sx={{ alignItems: "flex-start", justifyContent: "space-between", flexWrap: "wrap" }}
      >
        <Box sx={{ minWidth: 0 }}>
          {editing ? (
            <TextField
              autoFocus
              size="small"
              value={typed}
              onChange={(event) => setDraft(event.target.value)}
              onBlur={save}
              onKeyDown={(event) => {
                if (event.key === "Enter") {
                  event.preventDefault();
                  save();
                }
                if (event.key === "Escape") {
                  setDraft(null);
                  setEditing(false);
                }
              }}
              slotProps={{ htmlInput: { "aria-label": t("score.rename") } }}
              sx={{ width: { xs: "100%", sm: 320 } }}
            />
          ) : (
            <Stack direction="row" spacing={0.5} sx={{ alignItems: "center" }}>
              <Typography variant="h1" component="h1" sx={{ fontWeight: 600, lineHeight: 1.15 }}>
                {name}
              </Typography>
              {onRename && (
                <IconButton
                  size="small"
                  onClick={() => setEditing(true)}
                  aria-label={t("score.rename")}
                  title={t("score.rename")}
                >
                  <AnnotateIcon fontSize="small" />
                </IconButton>
              )}
            </Stack>
          )}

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
