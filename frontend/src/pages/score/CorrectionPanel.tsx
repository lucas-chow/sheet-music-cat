/**
 * The correction interface.
 *
 * The page as the recognition saw it, the notes it found, and the ones that
 * need a human: the low-confidence notes and the problems the grammar checker
 * reported. The user walks through them one at a time.
 */

import { Box, Button, Chip, Paper, Stack, Typography } from "@mui/material";
import { useEffect, useMemo, useState } from "react";

import type { OcrResultOut } from "../../api/schema";
import { useI18n } from "../../contexts/I18nContext";
import { API_BASE_URL, fetchOcrResult } from "../../services/api";

interface Props {
  scoreId: string;
  /** The note the user picked in the score. */
  onSelectNote?: (noteId: string) => void;
  /** The user wants to correct the note that is selected. */
  onCorrectNote?: (noteId: string) => void;
}

/** The low-confidence threshold the boxes are marked with. */
const LOW_CONFIDENCE = 0.75;

/** One thing that needs a human. */
interface Item {
  kind: "note" | "warning";
  noteId?: string;
  label: string;
  confidence: number | null;
  /** What the checker reported, for a warning. */
  detail?: string;
}

/**
 * The correction interface.
 *
 * The page is the preprocessed image, and the boxes are the ones the
 * recognition found on it — the same coordinate system (PRJ-MUS-07).
 */
export function CorrectionPanel({ scoreId, onSelectNote, onCorrectNote }: Props) {
  const { t } = useI18n();
  const [result, setResult] = useState<OcrResultOut | null>(null);
  const [page] = useState(1);
  const [index, setIndex] = useState(0);

  useEffect(() => {
    fetchOcrResult(scoreId)
      .then(setResult)
      .catch(() => setResult(null));
  }, [scoreId]);

  const notes = useMemo(() => result?.notes ?? [], [result]);
  const warnings = useMemo(() => result?.warnings ?? [], [result]);

  // The things to confirm: the notes the recognition was unsure about, and
  // what the grammar checker reported.
  const items = useMemo<Item[]>(() => {
    const doubtful = notes
      .filter((note) => (note.confidence ?? 1) < LOW_CONFIDENCE)
      .map((note) => ({
        kind: "note" as const,
        noteId: note.id,
        label: note.id,
        confidence: note.confidence ?? null,
      }));
    const reported = warnings.map((warning) => ({
      kind: "warning" as const,
      label: warning,
      confidence: null,
      detail: warning,
    }));
    return [...doubtful, ...reported];
  }, [notes, warnings]);

  const selected = items[index];
  const selectedNote = selected?.noteId
    ? notes.find((note) => note.id === selected.noteId)
    : undefined;

  function move(step: number) {
    if (items.length === 0) {
      return;
    }
    const next = (index + step + items.length) % items.length;
    setIndex(next);
    const item = items[next];
    if (item.noteId) {
      onSelectNote?.(item.noteId);
    }
  }

  if (notes.length === 0) {
    return (
      <Typography variant="body2" color="text.secondary">
        {t("correction.pick")}
      </Typography>
    );
  }

  return (
    <Stack spacing={1.5}>
      <Stack direction="row" spacing={1} sx={{ alignItems: "center" }}>
        <Box sx={{ flexGrow: 1 }}>
          <Typography variant="subtitle2">
            {t("correction.heading", { page, index: index + 1 })}
          </Typography>
          <Typography variant="caption" color="text.secondary">
            {t("correction.summary", {
              count: items.length,
              total: notes.length,
              threshold: Math.round(LOW_CONFIDENCE * 100),
            })}
          </Typography>
        </Box>
        <Button size="small" onClick={() => move(-1)} disabled={items.length === 0}>
          {t("correction.previous")}
        </Button>
        <Typography variant="body2">
          {index + 1}/{Math.max(items.length, 1)}
        </Typography>
        <Button size="small" onClick={() => move(1)} disabled={items.length === 0}>
          {t("correction.next")}
        </Button>
      </Stack>

      <Stack direction={{ xs: "column", md: "row" }} spacing={1.5}>
        <Paper variant="outlined" sx={{ p: 1.5, flexGrow: 1 }}>
          <Typography variant="caption" color="text.secondary" sx={{ display: "block", mb: 1 }}>
            {t("correction.original")}
          </Typography>
          <Box className="correction-image">
            <img alt={`page ${page}`} src={`${API_BASE_URL}/scores/${scoreId}/pages/${page}`} />
            {notes.map((note) => {
              const box = note.bbox;
              if (!box) {
                return null;
              }
              const isLow = (note.confidence ?? 1) < LOW_CONFIDENCE;
              const isSelected = note.id === selected?.noteId;
              return (
                <Box
                  key={note.id}
                  className={
                    isSelected ? "correction-box is-selected" : isLow ? "correction-box is-low" : "correction-box"
                  }
                  onClick={() => {
                    const position = items.findIndex((item) => item.noteId === note.id);
                    if (position >= 0) {
                      setIndex(position);
                    }
                    onSelectNote?.(note.id);
                  }}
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
        </Paper>

        <Paper variant="outlined" sx={{ p: 1.5, flexGrow: 1 }}>
          <Typography variant="caption" color="text.secondary" sx={{ display: "block", mb: 1 }}>
            {t("correction.result")}
          </Typography>
          <Stack direction="row" spacing={0.75} sx={{ flexWrap: "wrap", gap: 0.75 }}>
            {notes.map((note) => {
              const isLow = (note.confidence ?? 1) < LOW_CONFIDENCE;
              const isSelected = note.id === selected?.noteId;
              return (
                <Box
                  key={note.id}
                  className={isSelected ? "correction-digit is-selected" : isLow ? "correction-digit is-low" : "correction-digit"}
                  title={`${note.confidence ?? 0} `}
                  onClick={() => {
                    const position = items.findIndex((item) => item.noteId === note.id);
                    if (position >= 0) {
                      setIndex(position);
                    }
                    onSelectNote?.(note.id);
                  }}
                >
                  {note.degree === 0 ? "?" : note.degree}
                </Box>
              );
            })}
          </Stack>
        </Paper>
      </Stack>

      <Stack direction={{ xs: "column", md: "row" }} spacing={1.5}>
        <Paper variant="outlined" sx={{ p: 1.5, flexGrow: 1 }}>
          <Typography variant="caption" color="text.secondary" sx={{ display: "block", mb: 1 }}>
            {t("correction.items")}
          </Typography>
          <Stack spacing={0.75}>
            {items.map((item, position) => (
              <Stack
                key={`${item.kind}-${item.noteId ?? item.label}`}
                direction="row"
                spacing={1}
                sx={{
                  alignItems: "center",
                  px: 1,
                  py: 0.5,
                  borderRadius: 1,
                  cursor: "pointer",
                  bgcolor: position === index ? "action.selected" : "transparent",
                }}
                onClick={() => {
                  setIndex(position);
                  if (item.noteId) {
                    onSelectNote?.(item.noteId);
                  }
                }}
              >
                <Typography variant="body2" sx={{ flexGrow: 1 }}>
                  {item.label}
                </Typography>
                <Chip
                  size="small"
                  color={item.confidence !== null && item.confidence < 0.6 ? "warning" : "default"}
                  label={
                    item.confidence !== null
                      ? `${Math.round(item.confidence * 100)}%`
                      : t("correction.beatCount")
                  }
                />
              </Stack>
            ))}
            {items.length === 0 && (
              <Typography variant="body2" color="text.secondary">
                {t("correction.nothing")}
              </Typography>
            )}
          </Stack>
        </Paper>

        <Paper variant="outlined" sx={{ p: 1.5, flexGrow: 1 }}>
          <Typography variant="subtitle2" sx={{ mb: 0.5 }}>
            {selectedNote
              ? t("correction.detail", { note: selectedNote.id })
              : t("correction.detailWarning")}
          </Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mb: 1.5 }}>
            {selectedNote
              ? t("correction.detailBody", {
                  degree: selectedNote.degree,
                  confidence: Math.round((selectedNote.confidence ?? 0) * 100),
                })
              : selected?.detail}
          </Typography>
          <Stack direction="row" spacing={1}>
            <Button
              size="small"
              variant="contained"
              disabled={!selected}
              onClick={() => move(1)}
            >
              {t("correction.accept")}
            </Button>
            <Button
              size="small"
              variant="outlined"
              disabled={!selected?.noteId}
              onClick={() => selected?.noteId && onCorrectNote?.(selected.noteId)}
            >
              {t("correction.correct")}
            </Button>
            <Button size="small" disabled={!selected} onClick={() => move(1)}>
              {t("correction.skip")}
            </Button>
          </Stack>
        </Paper>
      </Stack>
    </Stack>
  );
}
