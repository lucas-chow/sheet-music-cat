/**
 * The notation: the staff, the numbered notation, or both.
 *
 * Both are drawn from the same score, so the two notations can be read
 * together, and the annotations sit on the notes of either (DEV-UI-15).
 */

import { Box } from "@mui/material";
import { useState } from "react";

import type { AnnotationOut, NumberedScoreOut } from "../../api/schema";
import type { MapAdapter } from "../../adapters/types";
import type { MeasureMap } from "../../adapters/measures";
import { AnnotationLayer } from "./AnnotationLayer";
import { DrawingLayer } from "./DrawingLayer";
import { EmptyCanvas, ScoreCanvas } from "./ScoreCanvas";
import { NumberedView } from "./NumberedView";
import { StaffView } from "./StaffView";

interface Props {
  /** The notation to show. */
  view: "staff" | "numbered" | "both";
  /** The score with its lyrics written in, or nothing yet. */
  staffMusicxml: string | null;
  /** The numbered notation of the score. */
  numbered: NumberedScoreOut | null;
  /** The lyrics of the numbered notation, by the note they belong to. */
  numberedLyrics?: Map<string, string>;
  /** The measures of the score, for the annotations. */
  measures: MeasureMap;
  /** The annotations on the score. */
  annotations: AnnotationOut[];
  /** The user is placing annotations. */
  isAnnotating: boolean;
  /** The user is drawing rather than annotating. */
  isDrawing: boolean;
  /** The kind of annotation being placed. */
  annotationType: "text" | "highlight" | "fingering" | "dynamic";
  /** The user placed an annotation. */
  onAddAnnotation: (annotation: {
    measureId: string;
    noteId: string;
    type: string;
    content: string;
  }) => void;
  /** What the canvas says when the score holds no music. */
  emptyMessage: string;
}

/** The notation on the page. */
export function NotationCanvas({
  view,
  staffMusicxml,
  numbered,
  numberedLyrics,
  measures,
  annotations,
  isAnnotating,
  isDrawing,
  annotationType,
  onAddAnnotation,
  emptyMessage,
}: Props) {
  // Each view measures its own notes and hands the adapter over, so the
  // annotation layer can find them (DEV-UI-14).
  const [staffAdapter, setStaffAdapter] = useState<MapAdapter | null>(null);
  const [numberedAdapter, setNumberedAdapter] = useState<MapAdapter | null>(null);
  const showsStaff = view === "staff" || view === "both";
  const showsNumbered = view === "numbered" || view === "both";

  return (
    <ScoreCanvas>
      {showsStaff && (
        // The layer is positioned against this box, so the box is what it
        // must be placed in: the notes are measured from the same origin.
        <Box sx={{ width: "100%", position: "relative" }}>
          {staffMusicxml ? (
            <StaffView musicxml={staffMusicxml} onAdapter={setStaffAdapter} />
          ) : (
            <EmptyCanvas message={emptyMessage} />
          )}
          <AnnotationLayer
            adapter={staffAdapter}
            measures={measures}
            annotations={annotations}
            isActive={isAnnotating}
            type={annotationType}
            onAdd={onAddAnnotation}
          />
          <DrawingLayer
            adapter={staffAdapter}
            measures={measures}
            isDrawing={isDrawing}
            onAdd={onAddAnnotation}
          />
        </Box>
      )}

      {showsNumbered && numbered && (
        <Box sx={{ width: "100%", position: "relative", mt: view === "both" ? 3 : 0 }}>
          <NumberedView
            score={numbered}
            onAdapter={setNumberedAdapter}
            lyrics={numberedLyrics}
          />
          <AnnotationLayer
            adapter={numberedAdapter}
            measures={measures}
            annotations={annotations}
            isActive={isAnnotating}
            type={annotationType}
            onAdd={onAddAnnotation}
          />
          <DrawingLayer
            adapter={numberedAdapter}
            measures={measures}
            isDrawing={isDrawing}
            onAdd={onAddAnnotation}
          />
        </Box>
      )}
    </ScoreCanvas>
  );
}
