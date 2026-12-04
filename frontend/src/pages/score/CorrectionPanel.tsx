/**
 * The correction interface.
 *
 * The page as the recognition saw it, the notes it found, and the ones that
 * need a human: the low-confidence notes and the problems the grammar checker
 * reported. The user walks through them one at a time.
 *
 * The file the score was uploaded from is beside it, so the user can see
 * what was uploaded against what was read.
 *
 * Everything here can be reached from the keyboard: the boxes on the picture,
 * the digits and the list are buttons (DEV-UI-03).
 */

import {
  Alert,
  Box,
  Button,
  ButtonBase,
  Chip,
  CircularProgress,
  IconButton,
  Link,
  List,
  ListItemButton,
  ListItemText,
  Paper,
  Stack,
  ToggleButton,
  ToggleButtonGroup,
  Tooltip,
  Typography,
} from "@mui/material";
import { useEffect, useMemo, useState } from "react";

import type { OcrNoteOut, OcrResultOut } from "../../api/schema";
import { BackIcon, ForwardIcon } from "../../components/icons";
import { useI18n } from "../../contexts/I18nContext";
import { API_BASE_URL, fetchOcrResult, scoreSourceUrl } from "../../services/api";

interface Props {
  scoreId: string;
  /** The name of the file the score was uploaded from, if it was uploaded. */
  sourceFilename?: string | null;
  /** How many pages the score has. */
  pageCount?: number;
  /** The note the user picked in the score. */
  onSelectNote?: (noteId: string) => void;
  /** The user wants to correct the note that is selected. */
  onCorrectNote?: (noteId: string) => void;
}

/** The confidence below which a note is marked for checking. */
const LOW_CONFIDENCE = 0.75;

/** The confidence below which a note is marked as certainly wrong. */
const VERY_LOW_CONFIDENCE = 0.6;

/** One thing that needs a human. */
interface Item {
  kind: "note" | "warning";
  noteId?: string;
  label: string;
  confidence: number | null;
  /** The degree the note was read as, for a note. */
  degree?: number;
  /** What the checker reported, for a warning. */
  detail?: string;
}

/** The correction interface. */
export function CorrectionPanel({
  scoreId,
  sourceFilename,
  pageCount = 1,
  onSelectNote,
  onCorrectNote,
}: Props) {
  const { t } = useI18n();
  const [result, setResult] = useState<OcrResultOut | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [page, setPage] = useState(1);
  const [index, setIndex] = useState(0);
  const [showingSource, setShowingSource] = useState(false);
  const [confirmed, setConfirmed] = useState<string[]>([]);
  // The size of the picture as it is drawn, so the boxes can be placed in
  // percentages and stay on their notes when the picture is scaled down.
  const [picture, setPicture] = useState<{ width: number; height: number } | null>(null);

  // The panel is remounted for each score, so the state starts empty every
  // time. A response that arrives after the score has changed is dropped.
  useEffect(() => {
    let current = true;
    fetchOcrResult(scoreId)
      .then((found) => {
        if (current) {
          setResult(found);
        }
      })
      .catch((reason: unknown) => {
        if (current) {
          setLoadError(reason instanceof Error ? reason.message : t("correction.failed"));
        }
      });
    return () => {
      current = false;
    };
  }, [scoreId, t]);

  const notes = useMemo(() => result?.notes ?? [], [result]);
  // Where each note sits in the whole list, so the names are readable.
  const positions = useMemo(() => {
    const found = new Map<string, number>();
    notes.forEach((note, position) => found.set(note.id, position));
    return found;
  }, [notes]);
  const warnings = useMemo(() => result?.warnings ?? [], [result]);

  // The things to confirm: the notes the recognition was unsure about, and
  // what the grammar checker reported. A note the user has already accepted
  // is not asked for again.
  const items = useMemo<Item[]>(() => {
    const doubtful = notes
      .filter((note) => (note.confidence ?? 1) < LOW_CONFIDENCE && !confirmed.includes(note.id))
      .map((note) => ({
        kind: "note" as const,
        noteId: note.id,
        label: describeNote(note, positions.get(note.id) ?? 0),
        confidence: note.confidence ?? null,
        degree: note.degree,
      }));
    const reported = warnings.map((warning) => ({
      kind: "warning" as const,
      label: warning.measure
        ? `${t("correction.bar", { bar: warning.measure })} · ${t(`correction.warning.${warning.kind}`)}`
        : t(`correction.warning.${warning.kind}`),
      confidence: null,
      detail: warning.detail,
    }));
    return [...doubtful, ...reported];
  }, [notes, warnings, confirmed, positions, t]);

  // Nothing has come back yet, and nothing has gone wrong either.
  const isLoading = result === null && loadError === null;

  const selected = items[index];

  /** Pick an item, and tell the score about it. */
  function select(noteId: string) {
    const position = items.findIndex((item) => item.noteId === noteId);
    if (position >= 0) {
      setIndex(position);
    }
    onSelectNote?.(noteId);
  }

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

  /** The user has read the note and accepts it. */
  function accept() {
    if (!selected?.noteId) {
      return;
    }
    setConfirmed((current) => [...current, selected.noteId as string]);
    move(1);
  }

  if (isLoading) {
    return (
      <Box sx={{ display: "flex", justifyContent: "center", py: 4 }}>
        <CircularProgress aria-label={t("correction.loading")} />
      </Box>
    );
  }

  return (
    <Stack spacing={1.5}>
      {loadError && <Alert severity="error">{loadError}</Alert>}

      <Stack direction={{ xs: "column", md: "row" }} spacing={1.5}>
        <Paper variant="outlined" sx={{ p: 1.5, flexGrow: 1, minWidth: 0 }}>
          <Stack
            direction="row"
            spacing={1}
            sx={{ alignItems: "center", justifyContent: "space-between", mb: 1, gap: 1 }}
          >
            <Typography variant="caption" color="text.secondary">
              {showingSource ? t("correction.uploaded") : t("correction.original")}
            </Typography>
            {!showingSource && pageCount > 1 && (
              <Stack direction="row" spacing={0.5} sx={{ alignItems: "center" }}>
                <IconButton
                  size="small"
                  onClick={() => setPage((current) => Math.max(1, current - 1))}
                  disabled={page <= 1}
                  aria-label={t("correction.previousPage")}
                >
                  <BackIcon fontSize="small" />
                </IconButton>
                <Typography variant="caption" color="text.secondary">
                  {t("correction.pageNumber", { page, count: pageCount })}
                </Typography>
                <IconButton
                  size="small"
                  onClick={() => setPage((current) => Math.min(pageCount, current + 1))}
                  disabled={page >= pageCount}
                  aria-label={t("correction.nextPage")}
                >
                  <ForwardIcon fontSize="small" />
                </IconButton>
              </Stack>
            )}
            {sourceFilename && (
              <ToggleButtonGroup
                size="small"
                exclusive
                value={showingSource ? "source" : "page"}
                onChange={(_event, value) => setShowingSource(value === "source")}
              >
                <ToggleButton value="page">{t("correction.page")}</ToggleButton>
                <ToggleButton value="source">{t("correction.uploaded")}</ToggleButton>
              </ToggleButtonGroup>
            )}
          </Stack>
          {showingSource ? (
            <SourceView scoreId={scoreId} filename={sourceFilename} />
          ) : (
            <Box className="correction-image">
              <img
                alt={t("correction.pageAlt", { page })}
                src={`${API_BASE_URL}/scores/${scoreId}/pages/${page}`}
                onLoad={(event) =>
                  setPicture({
                    width: event.currentTarget.naturalWidth,
                    height: event.currentTarget.naturalHeight,
                  })
                }
              />
              {notes.map((note) => {
                const box = note.bbox;
                if (!box || !picture) {
                  return null;
                }
                const isLow = (note.confidence ?? 1) < LOW_CONFIDENCE;
                const isSelected = note.id === selected?.noteId;
                return (
                  <ButtonBase
                    key={note.id}
                    className={
                      isSelected
                        ? "correction-box is-selected"
                        : isLow
                          ? "correction-box is-low"
                          : "correction-box"
                    }
                    onClick={() => select(note.id)}
                    aria-label={describeNote(note, positions.get(note.id) ?? 0)}
                    sx={{
                      left: `${(box[0] / picture.width) * 100}%`,
                      top: `${(box[1] / picture.height) * 100}%`,
                      width: `${(box[2] / picture.width) * 100}%`,
                      height: `${(box[3] / picture.height) * 100}%`,
                    }}
                  />
                );
              })}
            </Box>
          )}
        </Paper>

        <Paper
          variant="outlined"
          sx={{ p: 1.5, width: { xs: "100%", md: 320 }, flexShrink: 0 }}
        >
          <Typography variant="caption" color="text.secondary" sx={{ display: "block", mb: 1 }}>
            {t("correction.items")}
          </Typography>

          {items.length === 0 ? (
            <Typography variant="body2" color="text.secondary">
              {notes.length === 0 ? t("correction.noNotes") : t("correction.none")}
            </Typography>
          ) : (
            <>
              <Stack direction="row" spacing={1} sx={{ alignItems: "center", mb: 1 }}>
                <Button size="small" onClick={() => move(-1)}>
                  {t("correction.previous")}
                </Button>
                <Typography variant="body2">
                  {index + 1}/{items.length}
                </Typography>
                <Button size="small" onClick={() => move(1)}>
                  {t("correction.next")}
                </Button>
              </Stack>

              <List dense disablePadding sx={{ maxHeight: 320, overflowY: "auto" }}>
                {items.map((item, position) => (
                  <ListItemButton
                    key={`${item.kind}-${item.noteId ?? item.label}`}
                    selected={position === index}
                    onClick={() => {
                      setIndex(position);
                      if (item.noteId) {
                        onSelectNote?.(item.noteId);
                      }
                    }}
                  >
                    <ListItemText
                      primary={item.label}
                      secondary={
                        item.kind === "warning"
                          ? item.detail
                          : t("correction.readAs", { degree: item.degree ?? 0 })
                      }
                    />
                    {item.confidence !== null && (
                      <Chip
                        size="small"
                        color={item.confidence < VERY_LOW_CONFIDENCE ? "warning" : "default"}
                        label={`${Math.round(item.confidence * 100)}%`}
                      />
                    )}
                  </ListItemButton>
                ))}
              </List>

              <Stack direction="row" spacing={1} sx={{ mt: 1.5 }}>
                <Button
                  size="small"
                  variant="contained"
                  disabled={!selected}
                  onClick={accept}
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
            </>
          )}
        </Paper>
      </Stack>

      {notes.length > 0 && (
        <Paper variant="outlined" sx={{ p: 1.5 }}>
          <Typography variant="caption" color="text.secondary" sx={{ display: "block", mb: 1 }}>
            {t("correction.result")}
          </Typography>
          <Stack direction="row" sx={{ flexWrap: "wrap", gap: 0.75 }}>
            {notes.map((note) => {
              const isLow = (note.confidence ?? 1) < LOW_CONFIDENCE;
              const isSelected = note.id === selected?.noteId;
              return (
                <Tooltip
                  key={note.id}
                  title={
                    note.confidence === null
                      ? t("correction.noConfidence")
                      : t("correction.confidence", {
                          confidence: Math.round(note.confidence * 100),
                        })
                  }
                >
                  <ButtonBase
                    className={
                      isSelected
                        ? "correction-digit is-selected"
                        : isLow
                          ? "correction-digit is-low"
                          : "correction-digit"
                    }
                    onClick={() => select(note.id)}
                    aria-label={describeNote(note, positions.get(note.id) ?? 0)}
                  >
                    {note.degree === 0 ? "?" : note.degree}
                  </ButtonBase>
                </Tooltip>
              );
            })}
          </Stack>
        </Paper>
      )}
    </Stack>
  );
}

/**
 * What a note is called in the list.
 *
 * The note's id is a position, not a name — `n_0132` means nothing to the
 * user — so the bar it is in is used when the id carries one.
 */
function describeNote(note: OcrNoteOut, position: number): string {
  const measure = note.id.match(/_m(\d+)_/);
  if (measure) {
    return `Bar ${Number(measure[1]) + 1}`;
  }
  return `Note ${position + 1}`;
}

/**
 * The file the score was uploaded from.
 *
 * An image is shown as an image. A PDF cannot be shown in the page, so it
 * is a link that opens it — the browser reads PDFs itself.
 */
function SourceView({ scoreId, filename }: { scoreId: string; filename?: string | null }) {
  const { t } = useI18n();
  const url = scoreSourceUrl(scoreId);
  if (filename && filename.toLowerCase().endsWith(".pdf")) {
    return (
      <Stack spacing={1} sx={{ alignItems: "flex-start" }}>
        <Link href={url} target="_blank" rel="noreferrer">
          {t("correction.openFile", { filename })}
        </Link>
        <Typography variant="caption" color="text.secondary">
          {t("correction.pdfHint")}
        </Typography>
      </Stack>
    );
  }
  return (
    <Box className="correction-image">
      <img alt={filename ?? t("correction.uploaded")} src={url} />
    </Box>
  );
}
