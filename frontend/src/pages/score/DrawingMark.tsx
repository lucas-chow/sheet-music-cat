/**
 * A freehand mark, drawn on the sheet.
 *
 * The path is measured from the note it is anchored to, so the mark sits
 * on that note wherever the score is laid out.
 */

import { Box } from "@mui/material";

import { parsePath } from "./drawingPath";

interface Props {
  /** The path of the stroke, as it was stored. */
  path: string;
  /** How far from the left edge of the sheet the anchor is. */
  x: number;
  /** How far from the top edge of the sheet the anchor is. */
  y: number;
}

/** The mark itself. */
export function DrawingMark({ path, x, y }: Props) {
  const points = parsePath(path);
  if (points.length < 2) {
    return null;
  }

  return (
    <Box className="annotation-drawing" sx={{ left: x, top: y }}>
      <svg width="100%" height="100%" overflow="visible">
        <polyline
          points={points.map((point) => `${point.x},${point.y}`).join(" ")}
          fill="none"
          stroke="currentColor"
          strokeWidth={3}
          strokeLinecap="round"
        />
      </svg>
    </Box>
  );
}
