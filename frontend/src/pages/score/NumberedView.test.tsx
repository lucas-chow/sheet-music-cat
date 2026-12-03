import { render } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import type { NumberedScoreOut } from "../../api/schema";
import { NumberedView } from "./NumberedView";

const SCORE: NumberedScoreOut = {
  score_id: "sco_1",
  fifths: 0,
  time_signature: "4/4",
  measures: [
    {
      index: 1,
      barline: "single",
      notes: [
        { id: "n_01", degree: 1, octave: 0, duration: 1, dots: 0, accidental: null },
        { id: "n_02", degree: 3, octave: 1, duration: 0.5, dots: 0, accidental: null },
      ],
    },
  ],
};

describe("the numbered view", () => {
  it("gives every note its id, so the adapter can find it", () => {
    const { container } = render(<NumberedView score={SCORE} />);
    const first = container.querySelector('[data-note-id="n_01"]');
    const second = container.querySelector('[data-note-id="n_02"]');
    expect(first?.textContent).toBe("1");
    expect(second?.textContent).toContain("3");
  });

  it("shows a rest as a zero", () => {
    const withRest: NumberedScoreOut = {
      ...SCORE,
      measures: [
        {
          index: 1,
          barline: "single",
          notes: [
            { id: "n_03", degree: 0, octave: 0, duration: 1, dots: 0, accidental: null },
          ],
        },
      ],
    };
    const { container } = render(<NumberedView score={withRest} />);
    const rest = container.querySelector('[data-note-id="n_03"]');
    expect(rest?.className).toContain("is-rest");
  });
});
