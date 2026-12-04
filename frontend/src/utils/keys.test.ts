import { describe, expect, it } from "vitest";

import { TARGET_KEYS, keyName } from "./keys";

describe("the key signatures", () => {
  it("names every key the way a musician would", () => {
    expect(keyName(0)).toBe("C");
    expect(keyName(1)).toBe("G");
    expect(keyName(-1)).toBe("F");
    expect(keyName(-2)).toBe("B♭");
    expect(keyName(-5)).toBe("D♭");
    expect(keyName(-7)).toBe("C♭");
    expect(keyName(7)).toBe("C♯");
  });

  it("shows every key under its own name", () => {
    for (const key of TARGET_KEYS) {
      expect(key.name).toBe(keyName(key.fifths));
    }
  });

  it("shows the keys round the circle, once each", () => {
    const fifths = TARGET_KEYS.map((key) => key.fifths);
    expect(new Set(fifths).size).toBe(fifths.length);
    expect(fifths[0]).toBe(0);
    expect(fifths).toContain(-7);
    expect(fifths).toContain(7);
  });
});
