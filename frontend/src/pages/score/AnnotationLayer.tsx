/**
 * The annotation layer: the marks the user puts on the notes.
 *
 * Nothing here computes a position: the adapter is the only place that
 * knows where a note is (DEV-UI-14).
 */

import { Box, Button, Paper, Stack, TextField, Typography } from "@mui/material";
import { useState } from "react";

import type { AnnotationOut } from "../../api/schema";
import type { CoordinateAdapter } from "../../adapters/types";
import type { MeasureMap } from "../../adapters/measures";
import { measureOf } from "../../adapters/measures";
import { useI18n } from "../../contexts/I18nContext";
import { DrawingMark } from "./DrawingMark";

/** The kinds of annotation a note can carry. */
const TYPES = ["text", "highlight", "fingering", "dynamic"] as const;
type AnnotationType = (typeof TYPES)[number];

interface Props {
  adapter: CoordinateAdapter | null;
  measures: MeasureMap;
  annotations: AnnotationOut[];
  isActive: boolean;
  /** The kind the user is placing. */
  type: AnnotationType;
  onAdd: (annotation: {
    measureId: string;
    noteId: string;
    type: string;
    content: string;
  }) => void;
}

/**
 * The annotations, drawn at the position the adapter gives.
 */
export function AnnotationLayer({
  adapter,
  measures,
  annotations,
  isActive,
  type,
  onAdd,
}: Props) {
  const { t } = useI18n();
  const [selected, setSelected] = useState<string | null>(null);
  const [content, setContent] = useState("");

  const positions = adapter ? [...adapter.positions().values()] : [];

  function save() {
    if (!selected) {
      return;
    }
    onAdd({ measureId: measureOf(selected, measures), noteId: selected, type, content });
    setSelected(null);
    setContent("");
  }

  return (
    <Box className="annotation-layer" data-testid="annotation-layer">
      {isActive &&
        positions.map((position) => (
          <Box
            key={position.noteId}
            className="annotation-target"
            onClick={() => setSelected(position.noteId)}
            sx={{
              left: position.x,
              top: position.y,
              width: position.width,
              height: position.height,
            }}
          />
        ))}

      {annotations.map((annotation) => {
        const position = adapter?.positionOf(annotation.note_id ?? "");
        if (!position) {
          return null;
        }
        if (annotation.type === "drawing") {
          return (
            <DrawingMark
              key={annotation.id}
              path={annotation.content}
              x={position.x}
              y={position.y}
            />
          );
        }
        return (
          <Box
            key={annotation.id}
            // The mark is placed at the note: without this the offsets are
            // read as nothing, and every mark sits in the corner.
            sx={{ position: "absolute", left: position.x, top: position.y }}
          >
            {annotation.type === "highlight" ? (
              <Box
                className="annotation-highlight"
                sx={{ width: position.width, height: position.height }}
              />
            ) : (
              <Box className="annotation-label">{annotation.content}</Box>
            )}
          </Box>
        );
      })}

      {selected && (
        <Paper className="annotation-popover" elevation={6}>
          <Stack spacing={1} sx={{ width: 240 }}>
            <Typography variant="caption" color="text.secondary">
              {t(`annotation.types.${type}`)}
            </Typography>
            <TextField
              size="small"
              label={t("annotation.text")}
              value={content}
              onChange={(event) => setContent(event.target.value)}
            />
            <Stack direction="row" spacing={1}>
              <Button size="small" variant="contained" onClick={save}>
                {t("annotation.add")}
              </Button>
              <Button size="small" onClick={() => setSelected(null)}>
                {t("annotation.cancel")}
              </Button>
            </Stack>
          </Stack>
        </Paper>
      )}
    </Box>
  );
}
