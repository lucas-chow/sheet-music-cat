/**
 * The panels that open under the score: the lyrics, the corrections and the
 * notes.
 *
 * Each one is a panel of its own, so the page only has to say which one is
 * open.
 */

import { Box } from "@mui/material";
import { useState } from "react";

import type { LyricOut } from "../../api/schema";
import { CorrectionPanel } from "./CorrectionPanel";
import { LyricsEditor } from "./LyricsEditor";
import { NoteEditor } from "./NoteEditor";

/** The panels that sit under the score. */
type ScorePanel = "lyrics" | "correction" | "notes";

interface Props {
  /** The panel that is open, or none. */
  panel: ScorePanel | null;
  /** The score being edited. */
  scoreId: string;
  /** The name of the file the score was uploaded from, if it was uploaded. */
  sourceFilename?: string | null;
  /** How many pages the score has. */
  pageCount?: number;
  /** The lyrics of the score. */
  lyrics: LyricOut[];
  /** The notes the user can bind a lyric to. */
  noteIds: string[];
  /** The lyrics changed on the screen. */
  onLyricsChange: (lyrics: LyricOut[]) => void;
  /** The lyrics were saved. */
  onSaveLyrics: () => void;
  /** The note was changed on the server. */
  onNoteChanged: () => void;
  /** The user asked for the notes panel to open on a note. */
  onOpenNote?: (noteId: string) => void;
}

/** The panel that is open, under the score. */
export function ScorePanels({
  panel,
  scoreId,
  sourceFilename,
  pageCount,
  lyrics,
  noteIds,
  onLyricsChange,
  onSaveLyrics,
  onNoteChanged,
  onOpenNote,
}: Props) {
  // The correction panel picks the note the notes panel then edits.
  const [selectedNote, setSelectedNote] = useState<string | null>(null);

  if (!panel) {
    return null;
  }

  return (
    <Box sx={{ p: 2, borderTop: 1, borderColor: "divider" }}>
      {panel === "lyrics" && (
        <LyricsEditor
          lyrics={lyrics}
          noteIds={noteIds}
          onChange={onLyricsChange}
          onSave={onSaveLyrics}
        />
      )}

      {panel === "correction" && (
        <CorrectionPanel
          // The panel is remounted for each score, so its state starts empty.
          key={scoreId}
          scoreId={scoreId}
          sourceFilename={sourceFilename}
          pageCount={pageCount}
          onSelectNote={setSelectedNote}
          onCorrectNote={(noteId) => {
            setSelectedNote(noteId);
            onOpenNote?.(noteId);
          }}
        />
      )}

      {panel === "notes" && (
        <NoteEditor scoreId={scoreId} noteId={selectedNote} onChanged={onNoteChanged} />
      )}
    </Box>
  );
}
