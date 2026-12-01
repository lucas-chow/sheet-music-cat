import { describe, expect, it, vi } from "vitest";

import { ApiError, fetchHealth } from "./api";

describe("the API client", () => {
  it("returns the backend status", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(new Response(JSON.stringify({ status: "ok" }))),
    );
    await expect(fetchHealth()).resolves.toBe("ok");
  });

  it("raises an ApiError with the machine-readable code", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        new Response(JSON.stringify({ detail: "Not found", code: "NOT_FOUND" }), { status: 404 }),
      ),
    );
    await expect(fetchHealth()).rejects.toBeInstanceOf(ApiError);
  });
});
