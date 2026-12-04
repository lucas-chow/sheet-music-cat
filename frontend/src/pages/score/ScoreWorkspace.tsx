/**
 * The workspace of the score page: the player and the notation.
 *
 * The player sits above the sheet, so the tempo, the metronome and the
 * background track are within reach while the user reads the music.
 */

import { Alert, Box } from "@mui/material";

import type { AnnotationOut, NumberedScoreOut, ScoreDetailOut } from "../../api/schema";
import type { MeasureMap } from "../../adapters/measures";
import { useI18n } from "../../contexts/I18nContext";
import { NotationCanvas } from "./NotationCanvas";
import { Player } from "./Player";
import type { AnnotationType } from "./AnnotationToolbar";
import type { ScoreView } from "./ViewSwitch";

interface Props {
  /** The score being shown. */
  score: ScoreDetailOut;
  /** The notation to show. */
  view: ScoreView;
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
  annotationType: AnnotationType;
  /** The background track of the score. */
  backgroundUrl: string | null;
  /** The name of the background track, for the interface. */
  backgroundName: string | null;
  /** The background track could not be changed. */
  trackError: string | null;
  /** The user picked a file to upload as the background track. */
  onBackgroundUpload: (file: File) => void;
  /** The user asked for the background track to be removed. */
  onBackgroundRemove: () => void;
  /** The player changed the tempo. */
  onTempoChange: (tempo: number) => void;
  /** The user placed an annotation. */
  onAddAnnotation: (annotation: {
    measureId: string;
    noteId: string;
    type: string;
    content: string;
  }) => void;
}

/** The player and the notation, in the middle of the page. */
export function ScoreWorkspace({
  score,
  view,
  staffMusicxml,
  numbered,
  numberedLyrics,
  measures,
  annotations,
  isAnnotating,
  isDrawing,
  annotationType,
  backgroundUrl,
  backgroundName,
  trackError,
  onBackgroundUpload,
  onBackgroundRemove,
  onTempoChange,
  onAddAnnotation,
}: Props) {
  const { t } = useI18n();

  return (
    <Box sx={{ display: "flex", flexDirection: "column", flexGrow: 1, minWidth: 0 }}>
      <Player
        scoreId={score.id}
        measureCount={score.measure_count}
        backgroundUrl={backgroundUrl}
        backgroundName={backgroundName}
        onBackgroundUpload={onBackgroundUpload}
        onBackgroundRemove={onBackgroundRemove}
        onTempoChange={onTempoChange}
      />

      {trackError && (
        <Alert severity="error" sx={{ mx: { xs: 1.5, sm: 2 }, mb: 1 }}>
          {trackError}
        </Alert>
      )}

      <NotationCanvas
        view={view}
        staffMusicxml={staffMusicxml}
        numbered={numbered}
        numberedLyrics={numberedLyrics}
        measures={measures}
        annotations={annotations}
        isAnnotating={isAnnotating}
        isDrawing={isDrawing}
        annotationType={annotationType}
        onAddAnnotation={onAddAnnotation}
        emptyMessage={t("score.empty")}
      />
    </Box>
  );
}
