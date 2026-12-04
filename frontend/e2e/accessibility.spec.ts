/**
 * The accessibility suite.
 *
 * Every screen is scanned with axe-core; a WCAG 2.0/2.1/2.2 A/AA violation
 * fails the test (DEV-TEST-14). A clean run is not conformance on its own
 * (DEV-TEST-15) — the keyboard and the focus still need a human.
 */

import { expect, test, type Page } from "@playwright/test";

import { seedScore } from "./fixtures";

/**
 * The axe-core script, which is injected into the page.
 *
 * The path is relative to the working directory, which is the frontend
 * folder when the suite runs.
 */
const AXE_PATH = "node_modules/axe-core/axe.min.js";

/** The WCAG tags the scan checks. */
const TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"];

/** The violations on the page, in the words axe uses. */
async function violations(page: Page): Promise<string[]> {
  const result = await page.evaluate(
    async ([tags]) =>
      // The scan runs in the page, so axe has to be there.
      await (
        window as unknown as {
          axe: { run: (context: Document, options: unknown) => Promise<unknown> };
        }
      ).axe.run(document, {
        runOnly: { type: "tag", values: tags as string[] },
      }),
    [TAGS] as const,
  );
  return (result as { violations: { id: string; help: string; nodes: unknown[] }[] })
    .violations.map((violation) => `${violation.id}: ${violation.help} (${violation.nodes.length})`);
}

/**
 * Put axe on the page, so the scan can run.
 *
 * The script is added before the page loads, because the content security
 * policy of the application refuses a script added afterwards.
 */
async function withAxe(page: Page) {
  await page.addInitScript({ path: AXE_PATH });
}

test.describe("the accessibility of the screens", () => {
  test("the score library has no violations", async ({ page }) => {
    await withAxe(page);
    await page.goto("/");
    expect(await violations(page)).toEqual([]);
  });

  test("the score page has no violations", async ({ page, request }) => {
    const scoreId = await seedScore(request);

    await withAxe(page);
    await page.goto(`/score/${scoreId}`);
    await page.waitForSelector(".staff-view svg");
    expect(await violations(page)).toEqual([]);
  });

  test("the correction panel has no violations", async ({ page, request }) => {
    const scoreId = await seedScore(request);

    await withAxe(page);
    await page.goto(`/score/${scoreId}`);
    await page.getByRole("tab", { name: "Corrections" }).click();
    await page.waitForSelector(".correction-image img");
    // The boxes and the digits are buttons, so the keyboard can reach them —
    // axe says so when they are not.
    expect(await violations(page)).toEqual([]);
  });
});
