/** The coordinate adapter — the one place that knows where a note is on screen. */

/** Where a note sits on the screen. */
export interface NotePosition {
  noteId: string;
  x: number;
  y: number;
  width: number;
  height: number;
}

/** A map from a note id to its position. */
export type PositionMap = ReadonlyMap<string, NotePosition>;

/**
 * The adapter interface.
 *
 * The staff view and the numbered view each answer it, and everything that
 * draws on a note — the annotation layer, the highlight, the correction
 * overlay — goes through it (DEV-UI-14).
 */
export interface CoordinateAdapter {
  /** The position of every note the view knows about. */
  positions(): PositionMap;
  /** The position of one note, if the view knows it. */
  positionOf(noteId: string): NotePosition | undefined;
}

/** An adapter over a plain map, for the views that measure their own elements. */
export class MapAdapter implements CoordinateAdapter {
  private readonly map: Map<string, NotePosition>;

  constructor(entries: Iterable<NotePosition>) {
    this.map = new Map([...entries].map((entry) => [entry.noteId, entry]));
  }

  positions(): PositionMap {
    return this.map;
  }

  positionOf(noteId: string): NotePosition | undefined {
    return this.map.get(noteId);
  }
}
