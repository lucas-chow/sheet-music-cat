/**
 * The drawing layer: a freehand mark on the notation.
 *
 * The stroke is captured over the sheet and anchored to the note nearest
 * its start, so the mark travels with that note when the score is
 * transposed (DEV-UI-14).
 */

import type { CoordinateAdapter, NotePosition } from "../../adapters/types";
import type { MeasureMap } from "../../adapters/measures";
import { measureOf } from "../../adapters/measures";
import { DrawingOverlay, type DrawPoint } from "./DrawingOverlay";
import { toPath } from "./drawingPath";

interface Props {
  /** The adapter of the view the stroke is drawn on. */
  adapter: CoordinateAdapter | null;
  /** The measures of the score. */
  measures: MeasureMap;
  /** The user is drawing rather than annotating. */
  isDrawing: boolean;
  /** The user drew a stroke. */
  onAdd: (annotation: {
    measureId: string;
    noteId: string;
    type: string;
    content: string;
  }) => void;
}

/** The drawing layer, over the notation. */
export function DrawingLayer({ adapter, measures, isDrawing, onAdd }: Props) {
  /** The note a stroke starts nearest. */
  function anchorOf(points: DrawPoint[]): NotePosition | null {
    const positions = adapter ? [...adapter.positions().values()] : [];
    if (positions.length === 0) {
      return null;
    }
    const start = points[0];
    let nearest = positions[0];
    let nearestDistance = Number.POSITIVE_INFINITY;
    for (const position of positions) {
      const distance = Math.hypot(start.x - position.x, start.y - position.y);
      if (distance < nearestDistance) {
        nearestDistance = distance;
        nearest = position;
      }
    }
    return nearest;
  }

  function onDraw(points: DrawPoint[]) {
    const anchor = anchorOf(points);
    if (!anchor) {
      return;
    }
    // The path is measured from the note it is anchored to, so it moves
    // with the note.
    const relative = points.map((point) => ({
      x: point.x - anchor.x,
      y: point.y - anchor.y,
    }));
    onAdd({
      measureId: measureOf(anchor.noteId, measures),
      noteId: anchor.noteId,
      type: "drawing",
      content: toPath(relative),
    });
  }

  return <DrawingOverlay isActive={isDrawing} onDraw={onDraw} />;
}
