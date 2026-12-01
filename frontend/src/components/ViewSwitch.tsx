/** The three ways to look at a score. */

import { Stack, ToggleButton, ToggleButtonGroup } from "@mui/material";

/** How the score is displayed. */
export type ScoreView = "staff" | "numbered" | "side_by_side";

const VIEWS: { value: ScoreView; label: string }[] = [
  { value: "staff", label: "Staff" },
  { value: "numbered", label: "Numbered" },
  { value: "side_by_side", label: "Side by side" },
];

interface Props {
  view: ScoreView;
  onChange: (view: ScoreView) => void;
}

/** The switch between the notations. */
export function ViewSwitch({ view, onChange }: Props) {
  return (
    <Stack direction="row" spacing={1} sx={{ alignItems: "center" }}>
      <ToggleButtonGroup
        exclusive
        size="small"
        value={view}
        onChange={(_event, value: ScoreView | null) => {
          if (value) {
            onChange(value);
          }
        }}
      >
        {VIEWS.map((entry) => (
          <ToggleButton key={entry.value} value={entry.value}>
            {entry.label}
          </ToggleButton>
        ))}
      </ToggleButtonGroup>
    </Stack>
  );
}
