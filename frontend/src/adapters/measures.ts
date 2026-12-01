/** Which measure a note belongs to. */

import type { NumberedScoreOut } from "../api/schema";

/** A map from a note id to the measure it belongs to. */
export type MeasureMap = ReadonlyMap<string, string>;

/**
 * The measure of every note.
 *
 * The note id does not carry the measure — the measure order does. Both
 * notations read the same document, so the ids are the same on both sides
 * (PRJ-MUS-05).
 */
export function buildMeasureMap(score: NumberedScoreOut | null): MeasureMap {
  const map = new Map<string, string>();
  for (const measure of score?.measures ?? []) {
    for (const note of measure.notes) {
      map.set(note.id, `m${measure.index}`);
    }
  }
  return map;
}

/** The measure of one note, or the first measure when it is unknown. */
export function measureOf(noteId: string, map: MeasureMap): string {
  return map.get(noteId) ?? "m1";
}
