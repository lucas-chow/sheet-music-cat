/** The annotation layer: the marks the user puts on the notes. */

import { Box, MenuItem, Stack, TextField, Typography } from "@mui/material";
import { useState } from "react";

import type { AnnotationOut } from "../api/schema";
import type { CoordinateAdapter } from "../adapters/types";

const TYPES = ["text", "highlight", "fingering", "dynamic"] as const;
type AnnotationType = (typeof TYPES)[number];

interface Props {
  adapter: CoordinateAdapter | null;
  annotations: AnnotationOut[];
  isActive: boolean;
  onAdd: (annotation: {
    measureId: string;
    noteId: string;
    type: AnnotationType;
    content: string;
  }) => void;
}

/**
 * The annotations, drawn at the position the adapter gives.
 *
 * Nothing here computes a position: the adapter is the only place that knows
 * where a note is (DEV-UI-14).
 */
export function AnnotationLayer({ adapter, annotations, isActive, onAdd }: Props) {
  const [selected, setSelected] = useState<string | null>(null);
  const [type, setType] = useState<AnnotationType>("text");
  const [content, setContent] = useState("");

  const positions = adapter ? [...adapter.positions().values()] : [];

  function save() {
    if (!selected) {
      return;
    }
    onAdd({ measureId: measureOf(selected), noteId: selected, type, content });
    setSelected(null);
    setContent("");
  }

  return (
    <Box data-testid="annotation-layer" sx={{ position: "absolute", inset: 0 }}>
      {isActive &&
        positions.map((position) => (
          <Box
            key={position.noteId}
            onClick={() => setSelected(position.noteId)}
            sx={{
              position: "absolute",
              left: position.x,
              top: position.y,
              width: position.width,
              height: position.height,
              cursor: "pointer",
              borderRadius: 0.5,
              "&:hover": { bgcolor: "action.hover" },
            }}
          />
        ))}

      {annotations.map((annotation) => {
        const position = adapter?.positionOf(annotation.note_id ?? "");
        if (!position) {
          return null;
        }
        return (
          <Box
            key={annotation.id}
            sx={{ position: "absolute", left: position.x, top: position.y }}
          >
            {annotation.type === "highlight" ? (
              <Box
                sx={{
                  width: position.width,
                  height: position.height,
                  bgcolor: "rgba(255, 214, 0, 0.35)",
                }}
              />
            ) : (
              <Typography
                variant="caption"
                sx={{
                  display: "inline-block",
                  bgcolor: "primary.main",
                  color: "primary.contrastText",
                  px: 0.5,
                  borderRadius: 0.5,
                }}
              >
                {annotation.content}
              </Typography>
            )}
          </Box>
        );
      })}

      {selected && (
        <Box
          sx={{
            position: "absolute",
            left: 16,
            bottom: 16,
            bgcolor: "background.paper",
            border: 1,
            borderColor: "divider",
            borderRadius: 1,
            p: 2,
          }}
        >
          <Stack spacing={1} sx={{ width: 240 }}>
            <TextField
              select
              size="small"
              label="Kind"
              value={type}
              onChange={(event) => setType(event.target.value as AnnotationType)}
            >
              {TYPES.map((entry) => (
                <MenuItem key={entry} value={entry}>
                  {entry}
                </MenuItem>
              ))}
            </TextField>
            <TextField
              size="small"
              label="Text"
              value={content}
              onChange={(event) => setContent(event.target.value)}
            />
            <Stack direction="row" spacing={1}>
              <button type="button" onClick={save}>
                Add
              </button>
              <button type="button" onClick={() => setSelected(null)}>
                Cancel
              </button>
            </Stack>
          </Stack>
        </Box>
      )}
    </Box>
  );
}

/** The measure a note belongs to, from its id. */
function measureOf(noteId: string): string {
  const match = /m(\d+)/.exec(noteId);
  return match ? `m${match[1]}` : "m0";
}
