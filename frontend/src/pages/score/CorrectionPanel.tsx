/** The correction interface: the page with the boxes the recognition found. */

import { Box, Button, Stack, Typography } from "@mui/material";
import { useEffect, useState } from "react";

import type { OcrResultOut } from "../../api/schema";
import { useI18n } from "../../contexts/I18nContext";
import { API_BASE_URL, fetchOcrResult } from "../../services/api";

interface Props {
  scoreId: string;
  onSelectNote?: (noteId: string) => void;
}

/** The low-confidence threshold the boxes are marked with. */
const LOW_CONFIDENCE = 0.75;

/**
 * The correction interface.
 *
 * The page is the preprocessed image, and the boxes are the ones the
 * recognition found on it — the same coordinate system (PRJ-MUS-07).
 */
export function CorrectionPanel({ scoreId, onSelectNote }: Props) {
  const { t } = useI18n();
  const [result, setResult] = useState<OcrResultOut | null>(null);
  const [page] = useState(1);
  const [selected, setSelected] = useState(0);

  useEffect(() => {
    fetchOcrResult(scoreId)
      .then(setResult)
      .catch(() => setResult(null));
  }, [scoreId]);

  const notes = result?.notes ?? [];
  const lowConfidence = notes.filter((note) => (note.confidence ?? 1) < LOW_CONFIDENCE);

  function jumpToNext() {
    if (lowConfidence.length === 0) {
      return;
    }
    const next = (selected + 1) % lowConfidence.length;
    setSelected(next);
    onSelectNote?.(lowConfidence[next].id);
  }

  return (
    <Stack spacing={1}>
      <Stack direction="row" spacing={1} sx={{ alignItems: "center" }}>
        <Typography variant="body2" color="text.secondary" sx={{ flexGrow: 1 }}>
          {notes.length === 0
            ? t("correction.none")
            : t("correction.notes", {
                count: notes.length,
                low: lowConfidence.length,
                threshold: LOW_CONFIDENCE,
              })}
        </Typography>
        {lowConfidence.length > 0 && (
          <Button size="small" onClick={jumpToNext}>
            {t("correction.next")}
          </Button>
        )}
      </Stack>

      {notes.length === 0 ? (
        <Typography variant="body2" color="text.secondary">
          {t("correction.pick")}
        </Typography>
      ) : (
        <Box className="correction-image">
          <img alt={`page ${page}`} src={`${API_BASE_URL}/scores/${scoreId}/pages/${page}`} />
          {notes.map((note) => {
            const box = note.bbox;
            if (!box) {
              return null;
            }
            const isLow = (note.confidence ?? 1) < LOW_CONFIDENCE;
            return (
              <Box
                key={note.id}
                className={isLow ? "correction-box is-low" : "correction-box"}
                onClick={() => onSelectNote?.(note.id)}
                sx={{
                  left: box[0],
                  top: box[1],
                  width: box[2],
                  height: box[3],
                }}
              />
            );
          })}
        </Box>
      )}
    </Stack>
  );
}
