/**
 * The actions of the score page.
 *
 * Every write the user can make on a score goes through here, so the page
 * itself only holds what it draws (DEV-GEN-05).
 */

import { useCallback, useState } from "react";

import type { AnnotationOut, LyricOut, ScoreDetailOut } from "../../api/schema";
import {
  addAnnotation,
  changeScoreKey,
  deleteAnnotation,
  deleteTrack,
  downloadScoreExport,
  fetchScore,
  fetchSoundingScore,
  renameScore,
  saveLyrics,
  saveScore,
  setScoreInstrument,
  trackAudioUrl,
  transposeScore,
  uploadTrack,
} from "../../services/api";
import { useHistory } from "../../store/useHistory";

interface Options {
  /** The score being edited. */
  scoreId: string | undefined;
  /** The score the user is working on, for what it already holds. */
  score: ScoreDetailOut | null;
  /** The lyrics as they are on the screen. */
  lyrics: LyricOut[];
  /** The lyrics changed on the screen. */
  onLyricsChange: (lyrics: LyricOut[]) => void;
  /** The score was written back to the server. */
  onScoreChange: (score: ScoreDetailOut) => void;
  /** The annotations were written to the server. */
  onAnnotationAdded: (annotation: AnnotationOut) => void;
  /** The background track changed. */
  onTrackChange: (track: { name: string; url: string } | null) => void;
  /** Something went wrong. */
  onError: (message: string) => void;
}

/** What the score page can do to the score. */
export type ScoreActions = ReturnType<typeof useScoreActions>;

/** What the score page can do to the score. */
export function useScoreActions(options: Options) {
  const {
    scoreId,
    score,
    lyrics,
    onLyricsChange,
    onScoreChange,
    onAnnotationAdded,
    onTrackChange,
    onError,
  } = options;
  const history = useHistory(null);
  const [isSaving, setIsSaving] = useState(false);

  const restore = useCallback(
    async (step: () => void) => {
      step();
      const snapshot = history.current;
      if (!snapshot || !scoreId) {
        return;
      }
      setIsSaving(true);
      try {
        const saved = await saveScore(scoreId, snapshot.musicxml);
        onScoreChange(saved);
      } finally {
        setIsSaving(false);
      }
    },
    [history, onScoreChange, scoreId],
  );

  const addLyricAnnotation = useCallback(
    async (annotation: {
      measureId: string;
      noteId: string;
      type: string;
      content: string;
    }) => {
      if (!scoreId) {
        return;
      }
      const created = await addAnnotation(scoreId, {
        measure_id: annotation.measureId,
        note_id: annotation.noteId,
        type: annotation.type,
        content: annotation.content,
      });
      onAnnotationAdded(created);
    },
    [onAnnotationAdded, scoreId],
  );

  const saveScoreLyrics = useCallback(async () => {
    if (!scoreId) {
      return;
    }
    const saved = await saveLyrics(
      scoreId,
      lyrics.map((line) => ({
        verse: line.verse,
        text: line.text,
        note_id: line.note_id,
        position: line.position,
      })),
    );
    onLyricsChange(saved);
  }, [lyrics, onLyricsChange, scoreId]);

  const uploadBackground = useCallback(
    async (file: File) => {
      if (!scoreId) {
        return;
      }
      try {
        const uploaded = await uploadTrack(scoreId, file);
        onTrackChange({ name: uploaded.filename, url: trackAudioUrl(scoreId) });
      } catch (reason) {
        onError(reason instanceof Error ? reason.message : String(reason));
      }
    },
    [onError, onTrackChange, scoreId],
  );

  const removeBackground = useCallback(async () => {
    if (!scoreId) {
      return;
    }
    try {
      await deleteTrack(scoreId);
      onTrackChange(null);
    } catch (reason) {
      onError(reason instanceof Error ? reason.message : String(reason));
    }
  }, [onError, onTrackChange, scoreId]);

  const exportMusicXml = useCallback(async () => {
    if (!scoreId) {
      return;
    }
    try {
      await downloadScoreExport(scoreId, "musicxml");
    } catch (reason) {
      onError(reason instanceof Error ? reason.message : String(reason));
    }
  }, [onError, scoreId]);

  const transpose = useCallback(
    async (semitones: number) => {
      if (!scoreId) {
        return;
      }
      onScoreChange(await transposeScore(scoreId, semitones));
    },
    [onScoreChange, scoreId],
  );

  const resetTransposition = useCallback(async () => {
    if (!scoreId) {
      return;
    }
    // The backend moves the score and remembers where it now sits, so the
    // reset moves it back by as much as it was moved.
    onScoreChange(await transposeScore(scoreId, -(score?.transposition ?? 0)));
  }, [onScoreChange, score, scoreId]);

  const pickKey = useCallback(
    async (fifths: number) => {
      if (!scoreId) {
        return;
      }
      onScoreChange(await changeScoreKey(scoreId, fifths));
    },
    [onScoreChange, scoreId],
  );

  const rename = useCallback(
    async (title: string) => {
      if (!scoreId || !score) {
        return;
      }
      // The rename returns the score without its MusicXML, so the score on
      // the screen keeps the one it has.
      const renamed = await renameScore(scoreId, title);
      onScoreChange({ ...score, title: renamed.title });
    },
    [onScoreChange, score, scoreId],
  );

  const selectInstrument = useCallback(
    async (instrument: string) => {
      if (!scoreId) {
        return;
      }
      onScoreChange(await setScoreInstrument(scoreId, instrument));
    },
    [onScoreChange, scoreId],
  );

  const playSounding = useCallback(
    async (instrument: string) => {
      if (!scoreId) {
        return;
      }
      onScoreChange(await fetchSoundingScore(scoreId, instrument));
    },
    [onScoreChange, scoreId],
  );

  const showWritten = useCallback(async () => {
    if (!scoreId) {
      return;
    }
    onScoreChange(await fetchScore(scoreId));
  }, [onScoreChange, scoreId]);

  const clearDrawings = useCallback(
    async (drawings: { id: string }[]) => {
      if (!scoreId) {
        return;
      }
      await Promise.all(drawings.map((drawing) => deleteAnnotation(scoreId, drawing.id)));
    },
    [scoreId],
  );

  return {
    canUndo: history.canUndo,
    canRedo: history.canRedo,
    isSaving,
    restore,
    undo: () => void restore(history.undo),
    redo: () => void restore(history.redo),
    addAnnotation: addLyricAnnotation,
    saveLyrics: saveScoreLyrics,
    uploadBackground,
    removeBackground,
    exportMusicXml,
    transpose,
    resetTransposition,
    pickKey,
    rename,
    selectInstrument,
    playSounding,
    showWritten,
    clearDrawings,
  };
}
