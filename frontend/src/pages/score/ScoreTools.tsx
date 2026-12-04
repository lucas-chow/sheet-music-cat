/**
 * The tools beside the score: the inspector and the panels under it.
 *
 * The inspector holds what the score can be changed to — the key, the
 * instrument, what is shown — and the panels hold what the user is
 * working on: the lyrics, the corrections, the notes.
 */

import type { LyricOut, ScoreDetailOut } from "../../api/schema";
import type { MeasureMap } from "../../adapters/measures";
import { InspectorPanel } from "./InspectorPanel";
import { ScorePanels } from "./ScorePanels";
import type { ScoreDisplay } from "./useScoreDisplay";
import type { ScoreActions } from "./useScoreActions";

interface Props {
  /** The score being worked on. */
  score: ScoreDetailOut;
  /** The fifths count of the key the score is written in. */
  fifths: number;
  /** The lyrics of the score. */
  lyrics: LyricOut[];
  /** The measures of the score. */
  measures: MeasureMap;
  /** What the page shows, and the ways the user changes it. */
  display: ScoreDisplay;
  /** What the user can do to the score. */
  actions: ScoreActions;
  /** The lyrics changed on the screen. */
  onLyricsChange: (lyrics: LyricOut[]) => void;
  /** The note was changed on the server. */
  onNoteChanged: () => void;
}

/** The inspector and the panels, beside the score. */
export function ScoreTools({
  score,
  fifths,
  lyrics,
  measures,
  display,
  actions,
  onLyricsChange,
  onNoteChanged,
}: Props) {
  return (
    <>
      <InspectorPanel
        score={score}
        fifths={fifths}
        instrument={score.instrument}
        hasChords={display.hasChords}
        hasLyrics={display.hasLyrics}
        canUndo={actions.canUndo}
        canRedo={actions.canRedo}
        isSaving={actions.isSaving}
        onTranspose={(semitones) => void actions.transpose(semitones)}
        onResetTransposition={() => void actions.resetTransposition()}
        onPickKey={(key) => void actions.pickKey(key)}
        onSelectInstrument={(name) => void actions.selectInstrument(name)}
        isSounding={display.isSounding}
        onToggleSounding={(value) => {
          display.setIsSounding(value);
          void (value ? actions.playSounding(score.instrument) : actions.showWritten());
        }}
        onToggleChords={display.setHasChords}
        onToggleLyrics={display.setHasLyrics}
        onUndo={actions.undo}
        onRedo={actions.redo}
      />

      <ScorePanels
        panel={display.panel === "practice" ? null : display.panel}
        scoreId={score.id}
        sourceFilename={score.source_filename}
        lyrics={lyrics}
        noteIds={[...measures.keys()]}
        onLyricsChange={onLyricsChange}
        onSaveLyrics={() => void actions.saveLyrics()}
        onNoteChanged={onNoteChanged}
        onOpenNote={() => display.setPanel("notes")}
      />
    </>
  );
}
