/**
 * The lyrics of a score, as MusicXML.
 *
 * The lyrics live in their own table, bound to the note they belong to.
 * The staff view hands the MusicXML to Verovio, which engraves the lyrics
 * under the notes — so the lyrics are written into a copy of the score
 * before it is rendered, and the stored score is never touched.
 */

/** One lyric line, as the score holds it. */
export interface ScoreLyric {
  /** The note the lyric belongs to. */
  noteId: string | null;
  /** The verse the lyric is in, counting from one. */
  verse: number;
  /** The text of the lyric. */
  text: string;
}

/** The namespace MusicXML uses. */
const MUSICXML_NS = "http://www.musicxml.org/";

/**
 * Write the lyrics into a copy of the score.
 *
 * A note that already carries a lyric in the score gets the one from the
 * table instead, so the two never fight.
 */
export function withLyrics(musicxml: string, lyrics: ScoreLyric[]): string {
  const usable = lyrics.filter((lyric) => lyric.noteId && lyric.text.trim() !== "");
  if (usable.length === 0) {
    return musicxml;
  }

  const parsed = new DOMParser().parseFromString(musicxml, "application/xml");
  if (parsed.getElementsByTagName("parsererror").length > 0) {
    return musicxml;
  }

  const byNote = new Map<string, ScoreLyric[]>();
  for (const lyric of usable) {
    const existing = byNote.get(lyric.noteId as string) ?? [];
    existing.push(lyric);
    byNote.set(lyric.noteId as string, existing);
  }

  for (const note of Array.from(parsed.getElementsByTagName("note"))) {
    const lines = byNote.get(note.getAttribute("id") ?? "");
    if (!lines) {
      continue;
    }
    for (const old of Array.from(note.getElementsByTagName("lyric"))) {
      old.parentNode?.removeChild(old);
    }
    for (const line of lines) {
      note.appendChild(buildLyric(parsed, line));
    }
  }

  return new XMLSerializer().serializeToString(parsed);
}

/** The lyric element Verovio engraves. */
function buildLyric(parsed: Document, line: ScoreLyric): Element {
  const lyric = parsed.createElementNS(MUSICXML_NS, "lyric");
  lyric.setAttribute("number", String(line.verse));
  const syllabic = parsed.createElementNS(MUSICXML_NS, "syllabic");
  syllabic.textContent = "single";
  const text = parsed.createElementNS(MUSICXML_NS, "text");
  text.textContent = line.text;
  lyric.appendChild(syllabic);
  lyric.appendChild(text);
  return lyric;
}

/** The lyrics of a score, by the note they belong to. */
export function lyricsByNote(lyrics: ScoreLyric[]): Map<string, string> {
  const byNote = new Map<string, string>();
  for (const lyric of lyrics) {
    if (!lyric.noteId || !byNote.has(lyric.noteId)) {
      if (lyric.noteId) {
        byNote.set(lyric.noteId, lyric.text);
      }
      continue;
    }
    byNote.set(lyric.noteId, `${byNote.get(lyric.noteId)}${lyric.text}`);
  }
  return byNote;
}
