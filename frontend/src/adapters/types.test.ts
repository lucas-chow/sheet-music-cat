import { describe, expect, it } from "vitest";

import { MapAdapter } from "./types";

describe("the coordinate adapter", () => {
  const adapter = new MapAdapter([
    { noteId: "n_01", x: 10, y: 20, width: 30, height: 40 },
    { noteId: "n_02", x: 50, y: 20, width: 30, height: 40 },
  ]);

  it("finds a note by its id", () => {
    expect(adapter.positionOf("n_02")).toEqual({
      noteId: "n_02",
      x: 50,
      y: 20,
      width: 30,
      height: 40,
    });
  });

  it("answers nothing for a note it does not know", () => {
    expect(adapter.positionOf("n_99")).toBeUndefined();
  });

  it("holds every note it was given", () => {
    expect(adapter.positions().size).toBe(2);
  });
});
