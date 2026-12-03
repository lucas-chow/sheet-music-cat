/**
 * The score page: the score in the middle and the tools around it.
 */

import { expect, test } from "@playwright/test";

import { seedScore } from "./fixtures";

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
});
