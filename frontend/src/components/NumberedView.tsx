/** The numbered view: the score as DOM, one element per note. */

import { useEffect, useLayoutEffect, useRef } from "react";

import type { NumberedScoreOut } from "../api/schema";
import { MapAdapter } from "../adapters/types";
import type { NotePosition } from "../adapters/types";

/** The digits of the scale degrees, with the sharps and flats of the key. */
const SHARP_KEYS = ["F", "C", "G", "D", "A", "E", "B"];

/**
 * The numbered view.
 *
 * Every note is an element with the note id as its id, so the adapter can
 * measure it and the annotation layer can find it (DEV-UI-14).
 */
interface Props {
  score: NumberedScoreOut;
  /** The adapter the parent hands to the annotation layer. */
  onAdapter?: (adapter: MapAdapter) => void;
}

export function NumberedView({ score, onAdapter }: Props) {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const adapterRef = useRef(onAdapter);
  useEffect(() => {
    adapterRef.current = onAdapter;
  }, [onAdapter]);

  useLayoutEffect(() => {
    const container = containerRef.current;
    if (!container || score.measures.length === 0) {
      return;
    }
    const positions: NotePosition[] = [];
    for (const element of container.querySelectorAll<HTMLElement>("[data-note-id]")) {
      const noteId = element.dataset.noteId;
      if (!noteId) {
        continue;
      }
      const box = element.getBoundingClientRect();
      const origin = container.getBoundingClientRect();
      positions.push({
        noteId,
        x: box.left - origin.left,
        y: box.top - origin.top,
        width: box.width,
        height: box.height,
      });
    }
    adapterRef.current?.(new MapAdapter(positions));
  }, [score]);

  return (
    <div ref={containerRef} className="numbered-view" data-testid="numbered-view">
      {score.measures.map((measure) => (
        <div className="numbered-measure" key={measure.index}>
          {measure.notes.map((note) => (
            <span
              className={note.degree === 0 ? "numbered-note is-rest" : "numbered-note"}
              data-note-id={note.id}
              key={note.id}
              title={`degree ${note.degree}`}
            >
              {note.degree === 0 ? "0" : note.degree}
              {note.octave > 0 ? "̇".repeat(note.octave) : note.octave < 0 ? "̣".repeat(-note.octave) : ""}
            </span>
          ))}
          <span className="numbered-barline">{measure.barline === "final" ? "‖" : "|"}</span>
        </div>
      ))}
    </div>
  );
}

/** The accidentals of a key, for the interface. */
export function accidentalsOf(fifths: number): string[] {
  if (fifths > 0) {
    return SHARP_KEYS.slice(0, fifths);
  }
  return ["B", "E", "A", "D", "G", "C", "F"].slice(0, -fifths);
}
