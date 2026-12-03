/**
 * The library: the page the user lands on.
 */

import { expect, test } from "@playwright/test";

import { seedScore } from "./fixtures";

test.describe("the score library", () => {
  test("shows the scores that have been imported", async ({ page, request }) => {
    const scoreId = await seedScore(request);

    await page.goto("/");

    await expect(page.getByRole("heading", { name: "Score library" })).toBeVisible();

    const card = page.getByRole("link", { name: /e2e/ }).first();
    await expect(card).toBeVisible();

    await card.click();
    await expect(page).toHaveURL(new RegExp(`/score/${scoreId}$`));
  });

  test("the upload button is reachable", async ({ page }) => {
    await page.goto("/");
    await expect(page.getByRole("button", { name: /Upload a score/i })).toBeVisible();
  });
});
