/**
 * Drawing on the score: a freehand mark, saved as an annotation.
 *
 * The stroke is reported in the coordinates of the sheet it was drawn on,
 * so the caller can anchor it to a note.
 */

import { Box } from "@mui/material";
import { useRef, useState } from "react";

/** A point of the stroke, in the coordinates of the sheet. */
export interface DrawPoint {
  /** How far from the left edge of the sheet. */
  x: number;
  /** How far from the top edge of the sheet. */
  y: number;
}

interface Props {
  /** The user is drawing. */
  isActive: boolean;
  /** The user finished a stroke. */
  onDraw: (points: DrawPoint[]) => void;
}

/** The drawing overlay. */
export function DrawingOverlay({ isActive, onDraw }: Props) {
  const [points, setPoints] = useState<DrawPoint[]>([]);
  const drawing = useRef(false);
  const sheetRef = useRef<SVGSVGElement | null>(null);

  if (!isActive) {
    return null;
  }

  /** The point of the pointer, in the coordinates of the sheet. */
  function pointOf(event: React.PointerEvent<SVGSVGElement>): DrawPoint {
    const sheet = sheetRef.current;
    if (!sheet) {
      return { x: 0, y: 0 };
    }
    const box = sheet.getBoundingClientRect();
    return { x: event.clientX - box.left, y: event.clientY - box.top };
  }

  function start(event: React.PointerEvent<SVGSVGElement>) {
    drawing.current = true;
    // The stroke follows the pointer even outside the sheet.
    event.currentTarget.setPointerCapture(event.pointerId);
    setPoints([pointOf(event)]);
  }

  function move(event: React.PointerEvent<SVGSVGElement>) {
    if (!drawing.current) {
      return;
    }
    setPoints((current) => [...current, pointOf(event)]);
  }

  function stop() {
    if (!drawing.current) {
      return;
    }
    drawing.current = false;
    if (points.length > 1) {
      onDraw(points);
    }
    setPoints([]);
  }

  return (
    <Box
      data-testid="drawing-overlay"
      sx={{
        position: "absolute",
        top: 0,
        right: 0,
        bottom: 0,
        left: 0,
        pointerEvents: "auto",
        cursor: "crosshair",
      }}
    >
      <svg
        ref={sheetRef}
        width="100%"
        height="100%"
        onPointerDown={start}
        onPointerMove={move}
        onPointerUp={stop}
        onPointerCancel={stop}
      >
        {points.length > 1 && (
          <polyline
            points={points.map((point) => `${point.x},${point.y}`).join(" ")}
            fill="none"
            stroke="currentColor"
            strokeWidth={3}
            strokeLinecap="round"
          />
        )}
      </svg>
    </Box>
  );
}
