/**
 * The tab row of the score page.
 *
 * The tabs say what is under the score; the annotation tools sit on the
 * right, because they belong to the notation and not to the tab.
 */

import { Box, Divider, Stack, Tab, Tabs } from "@mui/material";

import { AnnotationToolbar, type AnnotationType } from "./AnnotationToolbar";
import { useI18n } from "../../contexts/I18nContext";

/** The panels that sit beside the score. */
export type Panel = "practice" | "lyrics" | "correction" | "notes";

interface Props {
  /** The panel that is open. */
  panel: Panel;
  /** The user picked another panel. */
  onPanelChange: (panel: Panel) => void;
  /** The kind of annotation being placed. */
  annotationType: AnnotationType;
  /** The user is drawing freehand rather than annotating. */
  isDrawing: boolean;
  /** The user picked another kind of annotation. */
  onAnnotationType: (type: AnnotationType) => void;
  /** The user started or stopped drawing. */
  onToggleDrawing: () => void;
  /** How many freehand marks there are to clear. */
  drawingCount: number;
  /** The user asked for the freehand marks to be cleared. */
  onClearDrawings: () => void;
}

/** The tab row of the score page. */
export function ScoreTabRow({
  panel,
  onPanelChange,
  annotationType,
  isDrawing,
  onAnnotationType,
  onToggleDrawing,
  drawingCount,
  onClearDrawings,
}: Props) {
  const { t } = useI18n();

  return (
    <>
      <Stack
        direction="row"
        spacing={2}
        sx={{ alignItems: "center", px: { xs: 1.5, sm: 2.5 }, pb: 1, flexWrap: "wrap" }}
      >
        <Tabs
          value={panel}
          onChange={(_event, value: Panel) => onPanelChange(value)}
          variant="scrollable"
          scrollButtons="auto"
          sx={{ minHeight: 40 }}
        >
          <Tab value="practice" label={t("score.practice")} />
          <Tab value="lyrics" label={t("score.lyrics")} />
          <Tab value="correction" label={t("score.correction")} />
          <Tab value="notes" label={t("score.notes")} />
        </Tabs>
        <Box sx={{ flexGrow: 1 }} />
        <AnnotationToolbar
          type={annotationType}
          isDrawing={isDrawing}
          drawingCount={drawingCount}
          onChange={onAnnotationType}
          onToggleDrawing={onToggleDrawing}
          onClearDrawings={onClearDrawings}
        />
      </Stack>
      <Divider />
    </>
  );
}
