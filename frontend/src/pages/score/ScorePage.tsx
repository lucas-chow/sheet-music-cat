/**
 * The score page: the score in the middle, the tools around it.
 *
 * The score is what the page is for, so it takes the room. The tools sit
 * beside it — the notation to show, the practice actions, the lyrics, the
 * corrections — and the player runs above the sheet.
 */

import { Box } from "@mui/material";
import { useMemo, useState } from "react";
import { useParams } from "react-router-dom";

import { AppShell } from "../../components/AppShell";
import { buildMeasureMap } from "../../adapters/measures";
import { displayMusicxml } from "../../utils/musicxmlDisplay";
import { lyricsByNote } from "../../utils/musicxmlLyrics";
import { ScoreError, ScoreLoading, ScoreNotFound } from "./ScorePageStates";
import { ScoreHeader } from "./ScoreHeader";
import { ScorePanels } from "./ScorePanels";
import { ScoreTabRow } from "./ScoreTabRow";
import { ScoreTools } from "./ScoreTools";
import { ScoreWorkspace } from "./ScoreWorkspace";
import { ViewSwitch } from "./ViewSwitch";
import { useScoreActions } from "./useScoreActions";
import { useScoreDisplay } from "./useScoreDisplay";
import { useScorePageData } from "./useScorePageData";

/** The score page. */
export function ScorePage() {
  const { scoreId } = useParams();
  const display = useScoreDisplay();
  const [trackError, setTrackError] = useState<string | null>(null);

  const page = useScorePageData({ scoreId });
  const { isLoading, error } = page;
  const {
    score,
    numbered,
    annotations,
    lyrics,
    track,
    setLyrics,
    setTrack,
    setEdited,
    addAnnotation,
    removeAnnotations,
  } =
    page;
  const measures = useMemo(() => buildMeasureMap(numbered), [numbered]);
  const lyricLines = useMemo(
    () => lyrics.map((line) => ({ noteId: line.note_id, verse: line.verse, text: line.text })),
    [lyrics],
  );
  const numberedLyrics = useMemo(() => lyricsByNote(lyricLines), [lyricLines]);
  const musicxml = score?.musicxml ?? null;
  // The score is copied before it is shown, so the chords and the lyrics the
  // user hides never reach the stored one.
  const staffMusicxml = useMemo(
    () =>
      musicxml
        ? displayMusicxml(musicxml, {
            hasChords: display.hasChords,
            hasLyrics: display.hasLyrics,
            lyricLines,
          })
        : null,
    [display.hasChords, display.hasLyrics, lyricLines, musicxml],
  );

  const drawings = annotations.filter((annotation) => annotation.type === "drawing");

  const actions = useScoreActions({
    scoreId,
    score,
    lyrics,
    onLyricsChange: setLyrics,
    onScoreChange: (changed) => setEdited({ id: changed.id, score: changed }),
    onAnnotationAdded: addAnnotation,
    onTrackChange: setTrack,
    onError: setTrackError,
  });

  // The freehand marks are cleared on the server and taken off the page.
  const clearDrawings = async () => {
    await actions.clearDrawings(drawings);
    removeAnnotations(drawings);
  };

  if (isLoading) {
    return <ScoreLoading />;
  }
  if (error) {
    return <ScoreError message={error} />;
  }
  if (!score) {
    return <ScoreNotFound />;
  }

  return (
    <AppShell
      title={score.title ?? score.id}
      onExport={() => void actions.exportMusicXml()}
    >
      <ScoreHeader
        score={score}
        fifths={numbered?.fifths ?? 0}
        timeSignature={numbered?.time_signature ?? "4/4"}
        tempo={display.tempo}
        onRename={(title) => void actions.rename(title)}
      >
        <ViewSwitch view={display.view} onChange={display.setView} />
      </ScoreHeader>

      <ScoreTabRow
        panel={display.panel}
        onPanelChange={display.setPanel}
        annotationType={display.annotationType}
        isDrawing={display.isDrawing}
        onAnnotationType={(next) => {
          display.setAnnotationType(next);
          display.setIsDrawing(false);
        }}
        onToggleDrawing={() => display.setIsDrawing((current) => !current)}
        drawingCount={drawings.length}
        onClearDrawings={() => void clearDrawings()}
      />

      <Box
        sx={{
          display: "flex",
          flexGrow: 1,
          minHeight: 0,
          flexDirection: { xs: "column", md: "row" },
        }}
      >
        <Box sx={{ display: "flex", flexDirection: "column", flexGrow: 1, minWidth: 0 }}>
          <ScoreWorkspace
            score={score}
            view={display.view}
            staffMusicxml={staffMusicxml}
            numbered={numbered}
            numberedLyrics={display.hasLyrics ? numberedLyrics : undefined}
            measures={measures}
            annotations={annotations}
            isAnnotating={!display.isDrawing}
            isDrawing={display.isDrawing}
            annotationType={display.annotationType}
            backgroundUrl={track?.url ?? null}
            backgroundName={track?.name ?? null}
            trackError={trackError}
            onBackgroundUpload={(file) => void actions.uploadBackground(file)}
            onBackgroundRemove={() => void actions.removeBackground()}
            onTempoChange={display.setTempo}
            onAddAnnotation={(annotation) => void actions.addAnnotation(annotation)}
          />

          {/* The panels the user works on are under the score, not beside it:
              they need the width of the sheet, not the width of a column. */}
          <ScorePanels
            panel={display.panel === "practice" ? null : display.panel}
            scoreId={score.id}
            sourceFilename={score.source_filename}
            pageCount={score.page_count}
            lyrics={lyrics}
            noteIds={[...measures.keys()]}
            onLyricsChange={setLyrics}
            onSaveLyrics={() => void actions.saveLyrics()}
            onNoteChanged={() => setEdited({ id: score.id, score })}
            onOpenNote={() => display.setPanel("notes")}
          />
        </Box>

          <ScoreTools
            score={score}
            fifths={numbered?.fifths ?? 0}
            display={display}
            actions={actions}
            />
        </Box>
      </AppShell>
    );
  }
