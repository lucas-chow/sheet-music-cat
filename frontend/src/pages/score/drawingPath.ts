/**
 * The path of a freehand mark.
 *
 * A stroke is stored as the points of the line, measured from the note it
 * is anchored to, so it travels with the note when the score is
 * transposed (DEV-UI-14).
 */

/** A point of a stroke. */
interface PathPoint {
  /** How far from the anchor, to the right. */
  x: number;
  /** How far from the anchor, downwards. */
  y: number;
}

/** The points of a stroke, as the string the annotation holds. */
export function toPath(points: PathPoint[]): string {
  return points.map((point) => `${point.x},${point.y}`).join(" ");
}

/** The points of a stroke, as they were stored. */
export function parsePath(content: string): PathPoint[] {
  return content
    .split(" ")
    .filter((part) => part.length > 0)
    .map((part) => {
      const [x, y] = part.split(",");
      return { x: Number(x) || 0, y: Number(y) || 0 };
    });
}
