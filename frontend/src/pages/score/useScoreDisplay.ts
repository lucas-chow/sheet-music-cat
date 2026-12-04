/**
 * The display state of the score page.
 *
 * Which notation is shown, which panel is open, what the annotation tool
 * is, what the sheet carries and how fast it plays — all of it is one
 * screen's view state, so it lives here and not in a context (DEV-UI-10).
 */

import { useState } from "react";
import type { Dispatch, SetStateAction } from "react";

import type { AnnotationType } from "./AnnotationToolbar";
import type { Panel } from "./ScoreTabRow";
import type { ScoreView } from "./ViewSwitch";

/** What the page shows, and the ways the user changes it. */
export interface ScoreDisplay {
  /** The notation to show. */
  view: ScoreView;
  /** The user picked another notation. */
  setView: Dispatch<SetStateAction<ScoreView>>;
  /** The panel that is open. */
  panel: Panel;
  /** The user picked another panel. */
  setPanel: Dispatch<SetStateAction<Panel>>;
  /** The kind of annotation being placed. */
  annotationType: AnnotationType;
  /** The user picked another kind of annotation. */
  setAnnotationType: Dispatch<SetStateAction<AnnotationType>>;
  /** The user is drawing freehand rather than annotating. */
  isDrawing: boolean;
  /** The user started or stopped drawing. */
  setIsDrawing: Dispatch<SetStateAction<boolean>>;
  /** The chord symbols are shown. */
  hasChords: boolean;
  /** The user showed or hid the chord symbols. */
  setHasChords: Dispatch<SetStateAction<boolean>>;
  /** The lyrics are shown. */
  hasLyrics: boolean;
  /** The user showed or hid the lyrics. */
  setHasLyrics: Dispatch<SetStateAction<boolean>>;
  /** The score is shown as it sounds, rather than as it is written. */
  isSounding: boolean;
  /** The user asked for the sounding pitch, or for the written one. */
  setIsSounding: Dispatch<SetStateAction<boolean>>;
  /** The tempo the player is set to, in beats per minute. */
  tempo: number;
  /** The player changed the tempo. */
  setTempo: Dispatch<SetStateAction<number>>;
}

/** The display state of the score page. */
export function useScoreDisplay(): ScoreDisplay {
  const [view, setView] = useState<ScoreView>("staff");
  const [panel, setPanel] = useState<Panel>("practice");
  const [annotationType, setAnnotationType] = useState<AnnotationType>("text");
  const [isDrawing, setIsDrawing] = useState(false);
  const [hasChords, setHasChords] = useState(true);
  const [hasLyrics, setHasLyrics] = useState(true);
  const [tempo, setTempo] = useState(90);
  const [isSounding, setIsSounding] = useState(false);

  return {
    view,
    setView,
    panel,
    setPanel,
    annotationType,
    setAnnotationType,
    isDrawing,
    setIsDrawing,
    hasChords,
    setHasChords,
    hasLyrics,
    setHasLyrics,
    isSounding,
    setIsSounding,
    tempo,
    setTempo,
  };
}
