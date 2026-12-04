/**
 * The score page: the score in the middle and the tools around it.
 */

import { expect, test } from "@playwright/test";

import { seedScore, seedUploadedScore } from "./fixtures";

test.describe("the score page", () => {
  test("engraves the staff and shows the lyrics under the notes", async ({ page, request }) => {
    const scoreId = await seedScore(request);

    await page.goto(`/score/${scoreId}`);

    // The staff is engraved by Verovio.
    await expect(page.locator(".staff-view > div > svg")).toBeVisible();

    // The lyrics are written into the score, so Verovio engraves them under
    // the notes they belong to.
    const lyrics = page.locator(".staff-view .verse, .staff-view .syl");
    await expect(lyrics.first()).toBeVisible();
  });

  test("the numbered view shows the digits and their lyrics", async ({ page, request }) => {
    const scoreId = await seedScore(request);

    await page.goto(`/score/${scoreId}`);

    await page.getByRole("button", { name: "Numbered" }).click();

    await expect(page.getByTestId("numbered-view")).toBeVisible();
    await expect(page.locator(".numbered-note").first()).toBeVisible();
    await expect(page.locator(".numbered-lyric").first()).toHaveText("one");
  });

  test("the side-by-side view shows both notations at once", async ({ page, request }) => {
    const scoreId = await seedScore(request);

    await page.goto(`/score/${scoreId}`);

    await page.getByRole("button", { name: "Both" }).click();

    await expect(page.locator(".staff-view > div > svg")).toBeVisible();
    await expect(page.getByTestId("numbered-view")).toBeVisible();
  });

  test("the background track can be uploaded", async ({ page, request }) => {
    const scoreId = await seedScore(request);

    await page.goto(`/score/${scoreId}`);

    await expect(page.getByRole("button", { name: /Upload an mp3/i })).toBeVisible();

    // The button is a label for the hidden file input.
    await page.locator('input[type="file"]').setInputFiles({
      name: "song.mp3",
      mimeType: "audio/mpeg",
      buffer: Buffer.from([
        0x49, 0x44, 0x33, 0x03, 0, 0, 0, 0, 0, 0,
        ...Buffer.from("background audio"),
      ]),
    });

    // The track is shown with its name.
    await expect(page.getByText("song.mp3")).toBeVisible();
  });

  test("the transpose panel offers the keys to play in", async ({ page, request }) => {
    const scoreId = await seedScore(request);

    await page.goto(`/score/${scoreId}`);

    await expect(page.getByRole("button", { name: "G♭", exact: true })).toBeVisible();
    await expect(page.getByRole("button", { name: "D♭", exact: true })).toBeVisible();
  });

  test("the transposition can be undone", async ({ page, request }) => {
    const scoreId = await seedScore(request);

    await page.goto(`/score/${scoreId}`);

    // The score starts in the key it was written in.
    await expect(page.getByText("Original key").first()).toBeVisible();

    await page.getByRole("button", { name: "+ semitone" }).click();
    await expect(page.getByText("+1 semitones")).toBeVisible();

    // The reset puts it back where it was.
    await page.getByRole("button", { name: "Reset", exact: true }).click();
    await expect(page.getByText("+1 semitones")).toBeHidden();
  });

  test("the instrument the score is written for is shown", async ({ page, request }) => {
    const scoreId = await seedScore(request);

    await page.goto(`/score/${scoreId}`);

    await expect(page.getByRole("heading", { name: "Show for which instrument" })).toBeVisible();
    await expect(page.getByRole("button", { name: "Piano", exact: true })).toBeVisible();
  });

  test("the instrument can be picked", async ({ page, request }) => {
    const scoreId = await seedScore(request);

    await page.goto(`/score/${scoreId}`);

    await page.getByRole("button", { name: "Flute", exact: true }).click();

    // The score is written for the flute now.
    await expect
      .poll(async () => {
        const answer = await request.get(`/api/v1/scores/${scoreId}`);
        const score = (await answer.json()) as { instrument?: string };
        return score.instrument;
      })
      .toBe("flute");
  });

  test("the target key can be picked", async ({ page, request }) => {
    const scoreId = await seedScore(request);

    await page.goto(`/score/${scoreId}`);

    // D flat is the key with five flats.
    await page.getByRole("button", { name: "D♭", exact: true }).click();

    await expect
      .poll(async () => {
        const answer = await request.get(`/api/v1/scores/${scoreId}`);
        const score = (await answer.json()) as { target_key?: string | null };
        return score.target_key;
      })
      .toBe("D♭");
  });

  test("the lyrics can be hidden and shown again", async ({ page, request }) => {
    const scoreId = await seedScore(request);

    await page.goto(`/score/${scoreId}`);

    const lyrics = page.locator(".staff-view .verse, .staff-view .syl");
    await expect(lyrics.first()).toBeVisible();

    // The display panel holds the toggle.
    await page.getByRole("button", { name: "Lyrics", exact: true }).click();

    await expect(lyrics.first()).toBeHidden();

    await page.getByRole("button", { name: "Lyrics", exact: true }).click();

    await expect(lyrics.first()).toBeVisible();
  });

  test("a freehand mark can be drawn on the score", async ({ page, request }) => {
    const scoreId = await seedScore(request);

    await page.goto(`/score/${scoreId}`);
    await page.waitForSelector(".staff-view svg");

    await page.getByRole("button", { name: "Draw", exact: true }).click();

    const sheet = page.locator(".staff-view").first();
    const box = await sheet.boundingBox();
    if (!box) {
      throw new Error("the staff view has no box");
    }

    // A stroke across the first notes of the score.
    await page.mouse.move(box.x + 40, box.y + 40);
    await page.mouse.down();
    await page.mouse.move(box.x + 90, box.y + 60, { steps: 8 });
    await page.mouse.up();

    // The mark is drawn on the sheet.
    await expect(page.locator(".annotation-drawing polyline")).toHaveCount(1);
  });

  test("the freehand marks can be cleared", async ({ page, request }) => {
    const scoreId = await seedScore(request);

    await page.goto(`/score/${scoreId}`);
    await page.waitForSelector(".staff-view svg");

    await page.getByRole("button", { name: "Draw", exact: true }).click();

    const sheet = page.locator(".staff-view").first();
    const box = await sheet.boundingBox();
    if (!box) {
      throw new Error("the staff view has no box");
    }
    await page.mouse.move(box.x + 40, box.y + 40);
    await page.mouse.down();
    await page.mouse.move(box.x + 90, box.y + 60, { steps: 8 });
    await page.mouse.up();

    await expect(page.locator(".annotation-drawing polyline")).toHaveCount(1);

    // The marks can be taken off the score again.
    await page.getByRole("button", { name: /Clear the marks/ }).click();

    await expect(page.locator(".annotation-drawing polyline")).toHaveCount(0);
  });

  test("the annotation sits on the note it belongs to", async ({ page, request }) => {
    const scoreId = await seedScore(request);

    await page.goto(`/score/${scoreId}`);
    await page.waitForSelector(".staff-view svg");

    await page.getByRole("button", { name: "Text", exact: true }).click();
    await page.locator(".annotation-target").first().click();

    const field = page.getByRole("textbox", { name: "Text" });
    await field.fill("here");
    await page.getByRole("button", { name: "Add" }).click();

    // The mark is drawn where the note is, not in the corner of the page.
    const label = page.locator(".annotation-label").first();
    const box = await label.boundingBox();
    const note = await page
      .locator(
        ".staff-view svg .notehead ellipse, .staff-view svg .notehead path, .staff-view svg .notehead use, .staff-view svg .notehead g > *",
      )
      .first()
      .boundingBox();
    if (!box || !note) {
      throw new Error("the mark or the note has no box");
    }
    expect(Math.abs(box.x - note.x)).toBeLessThan(40);
    expect(Math.abs(box.y - note.y)).toBeLessThan(40);
  });

  test("the annotation can be typed into", async ({ page, request }) => {
    const scoreId = await seedScore(request);

    await page.goto(`/score/${scoreId}`);
    await page.waitForSelector(".staff-view svg");

    // The note targets sit over the notes of the staff.
    await page.getByRole("button", { name: "Text", exact: true }).click();
    await page.locator(".annotation-target").first().click();

    // The dialog takes the typing.
    const field = page.getByRole("textbox", { name: "Text" });
    await field.fill("watch the high note");
    await expect(field).toHaveValue("watch the high note");

    await page.getByRole("button", { name: "Add" }).click();

    await expect(page.locator(".annotation-label")).toHaveText("watch the high note");
  });

  test("the language switches to Chinese", async ({ page }) => {
    await page.goto("/");

    await page.getByRole("button", { name: "Change the language" }).click();

    await expect(page.getByRole("heading", { name: "樂譜庫" })).toBeVisible();
  });

  test("the theme switches to dark", async ({ page }) => {
    await page.goto("/");

    const before = await page.locator("body").evaluate(
      (node) => getComputedStyle(node).backgroundColor,
    );

    await page.getByRole("button", { name: "The dark theme" }).click();

    await expect
      .poll(() => page.locator("body").evaluate((node) => getComputedStyle(node).backgroundColor))
      .not.toBe(before);
  });

  test("the notes stay readable in the dark theme", async ({ page, request }) => {
    const scoreId = await seedScore(request);

    await page.goto(`/score/${scoreId}`);
    await page.waitForSelector(".staff-view svg");

    await page.getByRole("button", { name: "The dark theme" }).click();
    await page.waitForTimeout(300);

    // The engraving is ink on paper: the painted notehead is not the
    // colour of the background any more.
    const ink = await page
      .locator(
        ".staff-view svg .notehead ellipse, .staff-view svg .notehead path, .staff-view svg .notehead use, .staff-view svg .notehead g > *",
      )
      .first()
      .evaluate((node) => getComputedStyle(node).fill);
    const paper = await page
      .locator("body")
      .evaluate((node) => getComputedStyle(node).backgroundColor);

    expect(ink).not.toBe(paper);
    expect(ink).not.toBe("rgb(0, 0, 0)");
  });

  test("the score can be renamed", async ({ page, request }) => {
    const scoreId = await seedScore(request);

    await page.goto(`/score/${scoreId}`);

    await page.getByRole("button", { name: "Rename the score" }).click();
    await page.getByLabel("Rename the score").fill("My Song");
    await page.getByLabel("Rename the score").press("Enter");

    await expect(page.getByRole("main").getByRole("heading", { name: "My Song" })).toBeVisible();

    // The name is kept on the server, so it is there when the page is
    // opened again.
    await page.reload();
    await expect(page.getByRole("main").getByRole("heading", { name: "My Song" })).toBeVisible();
  });

  test("the uploaded file is shown beside the page that was read", async ({ page, request }) => {
    const scoreId = await seedUploadedScore(request);

    await page.goto(`/score/${scoreId}`);
    await page.getByRole("tab", { name: "Corrections" }).click();

    // The page the recognition read.
    await expect(page.locator(".correction-image img")).toBeVisible();

    // The file the score was uploaded from.
    await page.getByRole("button", { name: "The uploaded file" }).click();
    await expect(page.locator(".correction-image img")).toHaveAttribute(
      "src",
      /\/scores\/.+\/source$/,
    );
  });
  test("the loop shows the bars it runs from and to", async ({ page, request }) => {
    const scoreId = await seedScore(request);

    await page.goto(`/score/${scoreId}`);
    await page.getByRole("button", { name: "A-B loop" }).click();

    // The range is shown, not only felt.
    await expect(page.getByText(/Bars \d+–\d+/)).toBeVisible();
  });

  test("the bar shows the app's name", async ({ page }) => {
    await page.goto("/");

    await expect(page.getByRole("banner").getByText("Sheet Music Studio")).toBeVisible();
  });
});
