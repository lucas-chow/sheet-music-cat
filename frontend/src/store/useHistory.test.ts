import { act, renderHook } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { useHistory } from "./useHistory";

describe("the undo stack", () => {
  it("starts with nothing to undo", () => {
    const { result } = renderHook(() => useHistory(null));
    expect(result.current.canUndo).toBe(false);
    expect(result.current.canRedo).toBe(false);
  });

  it("keeps the state that was pushed", () => {
    const { result } = renderHook(() => useHistory(null));
    act(() => result.current.push({ musicxml: "<score/>", label: "first" }));
    expect(result.current.current?.musicxml).toBe("<score/>");
  });

  it("steps back and forth", () => {
    const { result } = renderHook(() => useHistory({ musicxml: "<a/>", label: "loaded" }));
    act(() => result.current.push({ musicxml: "<b/>", label: "first" }));
    act(() => result.current.push({ musicxml: "<c/>", label: "second" }));
    expect(result.current.current?.musicxml).toBe("<c/>");
    expect(result.current.canUndo).toBe(true);

    act(() => result.current.undo());
    expect(result.current.current?.musicxml).toBe("<b/>");
    expect(result.current.canRedo).toBe(true);

    act(() => result.current.redo());
    expect(result.current.current?.musicxml).toBe("<c/>");
  });

  it("drops the redo history when a new state is pushed", () => {
    const { result } = renderHook(() => useHistory({ musicxml: "<a/>", label: "loaded" }));
    act(() => result.current.push({ musicxml: "<b/>", label: "first" }));
    act(() => result.current.undo());
    expect(result.current.canRedo).toBe(true);
    act(() => result.current.push({ musicxml: "<c/>", label: "other" }));
    expect(result.current.canRedo).toBe(false);
  });
});
