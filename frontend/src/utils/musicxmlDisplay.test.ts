import { describe, expect, it } from "vitest";

import { displayMusicxml } from "./musicxmlDisplay";

const SCORE = `<?xml version="1.0" encoding="UTF-8"?>
<score-partwise version="4.0">
  <part-list><score-part id="P1"><part-name>Music</part-name></score-part></part-list>
  <part id="P1">
    <measure number="1">
      <attributes><divisions>1</divisions><key><fifths>0</fifths></key></attributes>
      <harmony><root><root-step>C</root-step></root><kind>major</kind></harmony>
      <note id="n_01"><pitch><step>C</step><octave>4</octave></pitch><duration>1</duration><type>quarter</type></note>
    </measure>
  </part>
</score-partwise>`;

const LYRICS = [{ noteId: "n_01", verse: 1, text: "愛" }];

function tags(musicxml: string, tag: string): number {
  const parsed = new DOMParser().parseFromString(musicxml, "application/xml");
  return parsed.getElementsByTagName(tag).length;
}

describe("the score as the page shows it", () => {
  it("keeps the chord symbols when they are shown", () => {
    const shown = displayMusicxml(SCORE, { hasChords: true, hasLyrics: true, lyricLines: LYRICS });
    expect(tags(shown, "harmony")).toBe(1);
  });

  it("takes the chord symbols away when they are hidden", () => {
    const shown = displayMusicxml(SCORE, { hasChords: false, hasLyrics: true, lyricLines: LYRICS });
    expect(tags(shown, "harmony")).toBe(0);
    expect(tags(shown, "note")).toBe(1);
  });

  it("writes the lyrics in when they are shown", () => {
    const shown = displayMusicxml(SCORE, { hasChords: true, hasLyrics: true, lyricLines: LYRICS });
    expect(tags(shown, "lyric")).toBe(1);
  });

  it("leaves the score alone when everything is shown", () => {
    const shown = displayMusicxml(SCORE, { hasChords: true, hasLyrics: true, lyricLines: LYRICS });
    expect(tags(shown, "note")).toBe(1);
  });

  it("takes the lyrics away when they are hidden", () => {
    const written = displayMusicxml(SCORE, { hasChords: true, hasLyrics: true, lyricLines: LYRICS });
    const hidden = displayMusicxml(written, {
      hasChords: true,
      hasLyrics: false,
      lyricLines: LYRICS,
    });
    expect(tags(hidden, "lyric")).toBe(0);
  });
});
