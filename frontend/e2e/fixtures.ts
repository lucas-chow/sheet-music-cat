/**
 * The fixtures of the end-to-end suite.
 *
 * The suite seeds its own score through the API, so it never depends on
 * what happens to be in the developer's library, and it never touches the
 * developer's data folder (DEV-TEST-04).
 */

import type { APIRequestContext } from "@playwright/test";

/**
 * The path of the API, which sits behind the web server.
 *
 * The web server proxies `/api` to the API, so the browser and the fixtures
 * talk to one origin.
 */
const API_BASE = "/api/v1";

/**
 * A short score in the staff notation, with four notes in two measures.
 *
 * The notes carry ids, so the lyrics can be bound to them. The second
 * measure holds three beats where the time signature asks for four, so the
 * grammar checker has something to report — the correction list is never
 * empty in the suite.
 */
export const MUSICXML = `<?xml version="1.0" encoding="UTF-8"?>
<score-partwise version="4.0">
  <part-list><score-part id="P1"><part-name>Music</part-name></score-part></part-list>
  <part id="P1">
    <measure number="1">
      <attributes>
        <divisions>1</divisions>
        <key><fifths>0</fifths></key>
        <time><beats>4</beats><beat-type>4</beat-type></time>
        <clef><sign>G</sign><line>2</line></clef>
      </attributes>
      <note id="n_01"><pitch><step>C</step><octave>4</octave></pitch><duration>1</duration><type>quarter</type></note>
      <note id="n_02"><pitch><step>D</step><octave>4</octave></pitch><duration>1</duration><type>quarter</type></note>
      <note id="n_03"><pitch><step>E</step><octave>4</octave></pitch><duration>1</duration><type>quarter</type></note>
      <note id="n_04"><pitch><step>F</step><octave>4</octave></pitch><duration>1</duration><type>quarter</type></note>
    </measure>
    <measure number="2">
      <note id="n_05"><pitch><step>G</step><octave>4</octave></pitch><duration>1</duration><type>quarter</type></note>
      <note id="n_06"><pitch><step>E</step><octave>4</octave></pitch><duration>1</duration><type>quarter</type></note>
      <note id="n_07"><pitch><step>D</step><octave>4</octave></pitch><duration>1</duration><type>quarter</type></note>
    </measure>
  </part>
</score-partwise>`;

/** The syllables of the seeded score, one per note. */
export const LYRICS = ["one", "two", "three", "four", "five", "six", "seven"];

/**
 * A small PNG, as the bytes of a picture that was uploaded.
 *
 * It is a real PNG, so the browser shows it as a picture.
 */
export const UPLOADED_PNG = Buffer.from(
  "iVBORw0KGgoAAAANSUhEUgAAAAgAAAAICAYAAADED76LAAAAHElEQVQ4jWNgGAWjYBSMglEwCkbBKBgFo2AUAAAHkgABs0NkuwAAAABJRU5ErkJggg==",
  "base64",
);

/**
 * Import the fixture score and bind the lyrics to its notes.
 *
 * Returns the id of the new score.
 */
export async function seedScore(api: APIRequestContext): Promise<string> {
  const imported = await api.post(`${API_BASE}/scores/import`, {
    multipart: {
      file: {
        name: "e2e.musicxml",
        mimeType: "application/vnd.recordare.musicxml+xml",
        buffer: Buffer.from(MUSICXML),
      },
    },
  });
  if (!imported.ok()) {
    throw new Error(`the fixture score could not be imported: ${imported.status()}`);
  }
  const job = (await imported.json()) as { score_id?: string };
  const scoreId = job.score_id ?? "";
  if (!scoreId) {
    throw new Error("the import gave no score id");
  }

  const lyrics = await api.put(`${API_BASE}/scores/${scoreId}/lyrics`, {
    data: {
      lines: LYRICS.map((text, index) => ({
        verse: 1,
        text,
        note_id: `n_${(index + 1).toString().padStart(2, "0")}`,
        position: index,
      })),
    },
  });
  if (!lyrics.ok()) {
    throw new Error(`the fixture lyrics could not be saved: ${lyrics.status()}`);
  }
  return scoreId;
}

/**
 * Upload a picture and return the score id.
 *
 * A score that was uploaded has the file it came from, which is what the
 * correction interface shows beside the page that was read.
 */
export async function seedUploadedScore(api: APIRequestContext): Promise<string> {
  const uploaded = await api.post(`${API_BASE}/scores/upload`, {
    multipart: {
      file: {
        name: "uploaded.png",
        mimeType: "image/png",
        buffer: UPLOADED_PNG,
      },
    },
  });
  if (!uploaded.ok()) {
    throw new Error(`the fixture score could not be uploaded: ${uploaded.status()}`);
  }
  const job = (await uploaded.json()) as { score_id?: string };
  const scoreId = job.score_id ?? "";
  if (!scoreId) {
    throw new Error("the upload gave no score id");
  }
  return scoreId;
}
