/**
 * The key signatures, by their fifths count.
 *
 * The fifths count is the canonical spelling of a key — positive is sharps,
 * negative is flats, zero is C major — and it is what the backend speaks
 * (PRJ-MUS-02). The names here are the ones a musician would say.
 */

/** The name of the major key of every fifths count. */
const KEY_NAMES: Record<number, string> = {
  [-7]: "C♭",
  [-6]: "G♭",
  [-5]: "D♭",
  [-4]: "A♭",
  [-3]: "E♭",
  [-2]: "B♭",
  [-1]: "F",
  0: "C",
  1: "G",
  2: "D",
  3: "A",
  4: "E",
  5: "B",
  6: "F♯",
  7: "C♯",
};

/**
 * The keys in the order they are shown, going round the circle of fifths —
 * the order a musician thinks in.
 *
 * The list is built from the table above, so a key can never be shown under
 * the name of another one.
 */
const CIRCLE_OF_FIFTHS = [0, 1, 2, 3, 4, 5, 6, 7, -1, -2, -3, -4, -5, -6, -7];

/** The name of the key of a fifths count. */
export function keyName(fifths: number): string {
  return KEY_NAMES[fifths] ?? `C(${fifths})`;
}

/**
 * The keys the user can pick as the target, in the order they are shown.
 */
export const TARGET_KEYS: { fifths: number; name: string }[] = CIRCLE_OF_FIFTHS.map((fifths) => ({
  fifths,
  name: KEY_NAMES[fifths],
}));
