/**
 * The tools beside the score: the inspector.
 *
 * The inspector holds what the score can be changed to — the key, the
 * instrument, what is shown. The panels the user works on — the lyrics, the
 * corrections, the notes — are under the score, in `ScorePanels`.
 */

import type { ScoreDetailOut } from "../../api/schema";
import { InspectorPanel } from "./InspectorPanel";
import type { ScoreDisplay } from "./useScoreDisplay";
import type { ScoreActions } from "./useScoreActions";

interface Props {
  /** The score being worked on. */
  score: ScoreDetailOut;
  /** The fifths count of the key the score is written in. */
  fifths: number;
  /** What the page shows, and the ways the user changes it. */
  display: ScoreDisplay;
  /** What the user can do to the score. */
  actions: ScoreActions;
}

/** The inspector, beside the score. */
export function ScoreTools({ score, fifths, display, actions }: Props) {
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
    </>
  );
}
