/** The three ways to look at a score. */

import { ToggleButton, ToggleButtonGroup } from "@mui/material";

import { useI18n } from "../../contexts/I18nContext";
import { MusicNoteIcon, NumberedIcon, SideBySideIcon } from "../../components/icons";

/** How the score is displayed. */
export type ScoreView = "staff" | "numbered" | "both";

/** The switch between the notations. */
export function ViewSwitch({
  view,
  onChange,
}: {
  view: ScoreView;
  onChange: (view: ScoreView) => void;
}) {
  const { t } = useI18n();

  return (
    <ToggleButtonGroup
      exclusive
      size="small"
      value={view}
      onChange={(_event, value: ScoreView | null) => {
        if (value) {
          onChange(value);
        }
      }}
      aria-label={t("score.view.label")}
    >
      <ToggleButton value="staff" aria-label={t("score.view.staff")}>
        <MusicNoteIcon sx={{ mr: 0.75, fontSize: "1.1rem" }} />
        {t("score.view.staff")}
      </ToggleButton>
      <ToggleButton value="numbered" aria-label={t("score.view.numbered")}>
        <NumberedIcon sx={{ mr: 0.75, fontSize: "1.1rem" }} />
        {t("score.view.numbered")}
      </ToggleButton>
      <ToggleButton value="both" aria-label={t("score.view.both")}>
        <SideBySideIcon sx={{ mr: 0.75, fontSize: "1.1rem" }} />
        {t("score.view.both")}
      </ToggleButton>
    </ToggleButtonGroup>
  );
}
