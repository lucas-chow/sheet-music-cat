import { describe, expect, it } from "vitest";

import { lyricsByNote, withLyrics } from "./musicxmlLyrics";

const SCORE = `<?xml version="1.0" encoding="UTF-8"?>
<score-partwise version="4.0">
  <part-list><score-part id="P1"><part-name>Music</part-name></score-part></part-list>
  <part id="P1">
    <measure number="1">
      <attributes><divisions>1</divisions><key><fifths>0</fifths></key></attributes>
      <note id="n_01"><pitch><step>C</step><octave>4</octave></pitch><duration>1</duration><type>quarter</type></note>
      <note id="n_02"><pitch><step>E</step><octave>4</octave></pitch><duration>1</duration><type>quarter</type></note>
    </measure>
  </part>
</score-partwise>`;

describe("the lyrics of a score", () => {
  it("writes the lyric under the note it belongs to", () => {
    const written = withLyrics(SCORE, [{ noteId: "n_01", verse: 1, text: "愛" }]);
    const parsed = new DOMParser().parseFromString(written, "application/xml");
    const notes = Array.from(parsed.getElementsByTagName("note"));
    const first = notes[0].getElementsByTagName("lyric");
    const second = notes[1].getElementsByTagName("lyric");
    expect(first).toHaveLength(1);
    expect(first[0].getElementsByTagName("text")[0].textContent).toBe("愛");
    expect(second).toHaveLength(0);
  });

  it("keeps the verse the lyric is in", () => {
    const written = withLyrics(SCORE, [{ noteId: "n_01", verse: 2, text: "愛" }]);
    const parsed = new DOMParser().parseFromString(written, "application/xml");
    const lyric = parsed.getElementsByTagName("lyric")[0];
    expect(lyric.getAttribute("number")).toBe("2");
  });

  it("replaces the lyric the score already carries", () => {
    const withOne = withLyrics(SCORE, [{ noteId: "n_01", verse: 1, text: "愛" }]);
    const withTwo = withLyrics(withOne, [{ noteId: "n_01", verse: 1, text: "閃" }]);
    const parsed = new DOMParser().parseFromString(withTwo, "application/xml");
    const lyrics = parsed.getElementsByTagName("lyric");
    expect(lyrics).toHaveLength(1);
    expect(lyrics[0].getElementsByTagName("text")[0].textContent).toBe("閃");
  });

  it("leaves the score alone when there are no lyrics", () => {
    expect(withLyrics(SCORE, [])).toBe(SCORE);
  });

  it("gathers the lyrics of a note by the note", () => {
    const byNote = lyricsByNote([
      { noteId: "n_01", verse: 1, text: "愛" },
      { noteId: "n_02", verse: 1, text: "閃" },
    ]);
    expect(byNote.get("n_01")).toBe("愛");
    expect(byNote.get("n_02")).toBe("閃");
  });
});
