/**
 * The numbered view: the score as DOM, one element per note.
 *
 * The notation is printed the way a songbook prints it — the digits, the
 * underlines under a note that is shorter than a quarter, the dots that
 * mark the octave, and the lyric under the note it belongs to.
 */

import { useEffect, useLayoutEffect, useRef } from "react";

import type { NumberedScoreOut } from "../../api/schema";
import { MapAdapter } from "../../adapters/types";
import type { NotePosition } from "../../adapters/types";

/**
 * How many underlines a note carries.
 *
 * A note shorter than a quarter has one underline for each halving, so an
 * eighth note has one and a sixteenth has two.
 */
function underlineCount(duration: number): number {
  if (duration >= 1) {
    return 0;
  }
  return Math.round(-Math.log2(duration));
}

/** The accidental a note carries, or nothing. */
function accidentalOf(accidental: string | null): string {
  if (accidental === "#") {
    return "♯";
  }
  if (accidental === "b") {
    return "♭";
  }
  return "";
}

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
  /** The lyric under each note, by note id. */
  lyrics?: Map<string, string>;
}

export function NumberedView({ score, onAdapter, lyrics }: Props) {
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
            <span className="numbered-cell" key={note.id}>
              <span
                className={note.degree === 0 ? "numbered-note is-rest" : "numbered-note"}
                data-note-id={note.id}
                data-underline={underlineCount(note.duration)}
                title={`degree ${note.degree}`}
              >
                {accidentalOf(note.accidental)}
                {note.degree === 0 ? "0" : note.degree}
                {note.octave > 0 && (
                  <span className="numbered-octave above" aria-hidden="true">
                    {"•".repeat(note.octave)}
                  </span>
                )}
                {note.octave < 0 && (
                  <span className="numbered-octave below" aria-hidden="true">
                    {"•".repeat(-note.octave)}
                  </span>
                )}
              </span>
              {lyrics?.get(note.id) && (
                <span className="numbered-lyric">{lyrics.get(note.id)}</span>
              )}
            </span>
          ))}
          <span className="numbered-barline" aria-hidden="true">
            {measure.barline === "final" ? "‖" : "|"}
          </span>
        </div>
      ))}
    </div>
  );
}
