/** One score: the staff view, the numbered view, and the tools around them. */

import {
  Alert,
  Box,
  Button,
  CircularProgress,
  Paper,
  Stack,
  Tab,
  Tabs,
  Typography,
} from "@mui/material";
import { useEffect, useMemo, useState } from "react";
import { useParams } from "react-router-dom";

import type { AnnotationOut, LyricOut, ScoreDetailOut } from "../api/schema";
import { AnnotationLayer } from "../components/AnnotationLayer";
import { CorrectionPanel } from "../components/CorrectionPanel";
import { LyricsEditor } from "../components/LyricsEditor";
import { PracticeToolbar } from "../components/PracticeToolbar";
import type { ScoreView } from "../components/ViewSwitch";
import { ViewSwitch } from "../components/ViewSwitch";
import { DrawingOverlay } from "../components/DrawingOverlay";
import { NoteEditor } from "../components/NoteEditor";
import { NumberedView } from "../components/NumberedView";
import { Player } from "../components/Player";
import { useStaffView } from "../components/useStaffView";
import { useScore } from "../hooks/useScores";
import type { MapAdapter } from "../adapters/types";
import { buildMeasureMap } from "../adapters/measures";
import { addAnnotation, fetchAnnotations, fetchLyrics, saveLyrics, saveScore } from "../services/api";
import { useHistory } from "../store/useHistory";

/** The panels beside the score. */
type Panel = "score" | "lyrics" | "correction";

/** The score page. */
export function ScorePage() {
  const { scoreId } = useParams();
  const { data, isLoading, error } = useScore(scoreId);
  const [view, setView] = useState<ScoreView>("staff");
  const [panel, setPanel] = useState<Panel>("score");
  const [edited, setEdited] = useState<{ id: string; score: ScoreDetailOut | null }>({
    id: "",
    score: null,
  });
  const [annotations, setAnnotations] = useState<AnnotationOut[]>([]);
  const [lyrics, setLyrics] = useState<LyricOut[]>([]);
  const [isAnnotating, setIsAnnotating] = useState(false);
  const [numberedAdapter, setNumberedAdapter] = useState<MapAdapter | null>(null);
  const [selectedNote, setSelectedNote] = useState<string | null>(null);
  const [isDrawing, setIsDrawing] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const history = useHistory(null);
  const score = edited.id === scoreId ? edited.score : (data?.score ?? null);
  const measures = useMemo(() => buildMeasureMap(data?.numbered ?? null), [data?.numbered]);
  const staff = useStaffView(score?.musicxml ?? null);

  useEffect(() => {
    if (!scoreId) {
      return;
    }
    fetchAnnotations(scoreId).then(setAnnotations).catch(() => setAnnotations([]));
    fetchLyrics(scoreId).then(setLyrics).catch(() => setLyrics([]));
  }, [scoreId]);

  if (isLoading) {
    return <CircularProgress />;
  }
  if (error) {
    return <Alert severity="error">{error}</Alert>;
  }
  if (!score) {
    return <Alert severity="info">The score could not be opened.</Alert>;
  }

  const showStaff = view === "staff" || view === "side_by_side";
  const showNumbered = view === "numbered" || view === "side_by_side";

  async function restore(step: () => void) {
    step();
    const snapshot = history.current;
    if (!snapshot || !scoreId) {
      return;
    }
    setIsSaving(true);
    try {
      const saved = await saveScore(scoreId, snapshot.musicxml);
      setEdited({ id: saved.id, score: saved });
    } finally {
      setIsSaving(false);
    }
  }

  async function onAddAnnotation(annotation: {
    measureId: string;
    noteId: string;
    type: string;
    content: string;
  }) {
    if (!scoreId) {
      return;
    }
    const created = await addAnnotation(scoreId, {
      measure_id: annotation.measureId,
      note_id: annotation.noteId,
      type: annotation.type,
      content: annotation.content,
    });
    setAnnotations((current) => [...current, created]);
  }

  async function onSaveLyrics() {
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
    setLyrics(saved);
  }

  return (
    <Stack spacing={2}>
      <Stack direction="row" spacing={2} sx={{ alignItems: "center" }}>
        <Typography variant="h2" component="h2" sx={{ flexGrow: 1 }}>
          {score.title ?? score.id}
        </Typography>
        <ViewSwitch view={view} onChange={setView} />
      </Stack>

      <Player scoreId={score.id} />

      <PracticeToolbar
        score={score}
        onChanged={(changed) => {
          history.push({ musicxml: changed.musicxml ?? "", label: "transpose" });
          setEdited({ id: score.id, score: changed });
        }}
        canUndo={history.canUndo}
        canRedo={history.canRedo}
        onUndo={() => void restore(history.undo)}
        onRedo={() => void restore(history.redo)}
        isSaving={isSaving}
      />

      <Tabs value={panel} onChange={(_event, value: Panel) => setPanel(value)}>
        <Tab label="Score" value="score" />
        <Tab label="Lyrics" value="lyrics" />
        <Tab label="Correction" value="correction" />
      </Tabs>

      {panel === "score" && (
        <Stack direction={view === "side_by_side" ? "row" : "column"} spacing={2}>
          {showStaff && (
            <Paper variant="outlined" sx={{ p: 2, flexGrow: 1, overflowX: "auto", position: "relative" }}>
              {staff.svg ? (
                <Box
                  className="staff-view"
                  data-testid="staff-view"
                  sx={{ "& svg": { width: "100%", height: "auto" } }}
                  dangerouslySetInnerHTML={{ __html: staff.svg }}
                />
              ) : (
                <Typography variant="body2">The score is empty.</Typography>
              )}
              <DrawingOverlay
                isActive={isDrawing}
                onDraw={(path) =>
                  void onAddAnnotation({
                    measureId: "m1",
                    noteId: "",
                    type: "drawing",
                    content: path,
                  })
                }
              />
              <AnnotationLayer
                adapter={staff.adapter}
                measures={measures}
                annotations={annotations}
                isActive={isAnnotating}
                onAdd={(annotation) => void onAddAnnotation(annotation)}
              />
            </Paper>
          )}
          {showNumbered && data?.numbered && (
            <Paper variant="outlined" sx={{ p: 2, flexGrow: 1, position: "relative" }}>
              {data.numbered && (
                <NumberedView score={data.numbered} onAdapter={setNumberedAdapter} />
              )}
              <AnnotationLayer
                adapter={numberedAdapter}
                measures={measures}
                annotations={annotations}
                isActive={isAnnotating}
                onAdd={(annotation) => void onAddAnnotation(annotation)}
              />
            </Paper>
          )}
          <Stack direction="row" spacing={1}>
            <Button
              size="small"
              variant={isAnnotating ? "contained" : "outlined"}
              onClick={() => setIsAnnotating((current) => !current)}
            >
              {isAnnotating ? "Stop annotating" : "Annotate the notes"}
            </Button>
          </Stack>
        </Stack>
      )}

      {panel === "lyrics" && (
        <Paper variant="outlined" sx={{ p: 2 }}>
          <LyricsEditor
            lyrics={lyrics}
            noteIds={[...measures.keys()]}
            onChange={setLyrics}
            onSave={() => void onSaveLyrics()}
          />
        </Paper>
      )}

      {panel === "correction" && (
        <Stack direction={{ xs: "column", md: "row" }} spacing={2}>
          <Paper variant="outlined" sx={{ p: 2, flexGrow: 1 }}>
            <CorrectionPanel scoreId={score.id} onSelectNote={setSelectedNote} />
          </Paper>
          <Paper variant="outlined" sx={{ p: 2, width: 260 }}>
            <NoteEditor
              scoreId={score.id}
              noteId={selectedNote}
              onChanged={() => setEdited({ id: score.id, score })}
            />
            <Stack direction="row" spacing={1} sx={{ mt: 2 }}>
              <button type="button" onClick={() => setIsDrawing((current) => !current)}>
                {isDrawing ? "Stop drawing" : "Draw on the score"}
              </button>
            </Stack>
          </Paper>
        </Stack>
      )}
    </Stack>
  );
}
