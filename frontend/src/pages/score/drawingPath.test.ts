import { describe, expect, it } from "vitest";

import { parsePath, toPath } from "./drawingPath";

describe("the path of a freehand mark", () => {
  it("keeps the points it was given", () => {
    const points = [
      { x: 3, y: 4 },
      { x: 10, y: 20 },
    ];
    expect(parsePath(toPath(points))).toEqual(points);
  });

  it("reads a path back from the string the annotation holds", () => {
    expect(parsePath("3,4 10,20")).toEqual([
      { x: 3, y: 4 },
      { x: 10, y: 20 },
    ]);
  });

  it("reads an empty path as no points", () => {
    expect(parsePath("")).toEqual([]);
  });

  it("reads a broken point as the origin", () => {
    expect(parsePath("a,b")).toEqual([{ x: 0, y: 0 }]);
  });
});
