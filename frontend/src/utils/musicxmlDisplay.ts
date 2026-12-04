/**
 * The score as the page shows it.
 *
 * The chord symbols and the lyrics can each be hidden, so the sheet holds
 * only what the user asked for. The changes are made on a copy of the
 * score, so the stored one is never touched — the same rule the lyrics
 * follow.
 */

import { withLyrics, type ScoreLyric } from "./musicxmlLyrics";

/** What the page shows of the score. */
interface DisplayOptions {
  /** The chord symbols are shown. */
  hasChords: boolean;
  /** The lyrics are shown. */
  hasLyrics: boolean;
  /** The lyrics of the score, by the note they belong to. */
  lyricLines: ScoreLyric[];
}

/** The score, with the parts the user hid taken out. */
export function displayMusicxml(musicxml: string, options: DisplayOptions): string {
  const hidden = hiddenTags(musicxml, options);
  return options.hasLyrics ? withLyrics(hidden, options.lyricLines) : hidden;
}

/** The score without the elements the user hid. */
function hiddenTags(musicxml: string, options: DisplayOptions): string {
  const tags = [...(options.hasChords ? [] : ["harmony"]), ...(options.hasLyrics ? [] : ["lyric"])];
  if (tags.length === 0) {
    return musicxml;
  }
  const parsed = new DOMParser().parseFromString(musicxml, "application/xml");
  if (parsed.getElementsByTagName("parsererror").length > 0) {
    return musicxml;
  }
  for (const tag of tags) {
    for (const element of Array.from(parsed.getElementsByTagName(tag))) {
      element.parentNode?.removeChild(element);
    }
  }
  return new XMLSerializer().serializeToString(parsed);
}
