/** Drawing on the score: a freehand mark, saved as an annotation. */

import { Box } from "@mui/material";
import { useRef, useState } from "react";

interface Props {
  isActive: boolean;
  onDraw: (path: string) => void;
}

/** The drawing overlay. */
export function DrawingOverlay({ isActive, onDraw }: Props) {
  const [points, setPoints] = useState<{ x: number; y: number }[]>([]);
  const drawing = useRef(false);

  if (!isActive) {
    return null;
  }

  function start(event: React.PointerEvent<SVGSVGElement>) {
    drawing.current = true;
    const box = event.currentTarget.getBoundingClientRect();
    setPoints([{ x: event.clientX - box.left, y: event.clientY - box.top }]);
  }

  function move(event: React.PointerEvent<SVGSVGElement>) {
    if (!drawing.current) {
      return;
    }
    const box = event.currentTarget.getBoundingClientRect();
    setPoints((current) => [...current, { x: event.clientX - box.left, y: event.clientY - box.top }]);
  }

  function stop() {
    if (!drawing.current) {
      return;
    }
    drawing.current = false;
    if (points.length > 1) {
      onDraw(points.map((point) => `${point.x},${point.y}`).join(" "));
    }
    setPoints([]);
  }

  return (
    <Box
      data-testid="drawing-overlay"
      sx={{ position: "absolute", inset: 0, pointerEvents: isActive ? "auto" : "none" }}
    >
      <svg
        width="100%"
        height="100%"
        onPointerDown={start}
        onPointerMove={move}
        onPointerUp={stop}
        onPointerLeave={stop}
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
