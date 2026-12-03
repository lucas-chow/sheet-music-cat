/**
 * The annotation toolbar: the kinds of mark the user can put on the notes.
 *
 * The tool stays chosen until another one is picked, so a passage can be
 * marked without going back to the toolbar for every note.
 */

import { Button, Stack, Typography } from "@mui/material";

import { useI18n } from "../../contexts/I18nContext";
import { AnnotateIcon, DrawIcon, FingeringIcon, HighlightIcon } from "../../components/icons";

/** The kinds of annotation a note can carry. */
const ANNOTATION_TYPES = ["text", "highlight", "fingering", "dynamic"] as const;

/** The kind of annotation the user is placing. */
export type AnnotationType = (typeof ANNOTATION_TYPES)[number];

interface Props {
  /** The kind being placed. */
  type: AnnotationType;
  /** The user is drawing freehand rather than annotating. */
  isDrawing: boolean;
  /** The user picked another kind. */
  onChange: (type: AnnotationType) => void;
  /** The user started or stopped drawing. */
  onToggleDrawing: () => void;
}

/** The annotation toolbar. */
export function AnnotationToolbar({ type, isDrawing, onChange, onToggleDrawing }: Props) {
  const { t } = useI18n();

  return (
    <Stack direction="row" spacing={1} sx={{ alignItems: "center" }}>
      <Typography variant="caption" color="text.secondary">
        {t("score.annotate")}
      </Typography>
      <Button
        size="small"
        variant={type === "text" && !isDrawing ? "contained" : "outlined"}
        color="inherit"
        startIcon={<AnnotateIcon />}
        onClick={() => onChange("text")}
      >
        {t("annotation.types.text")}
      </Button>
      <Button
        size="small"
        variant={type === "highlight" ? "contained" : "outlined"}
        color="inherit"
        startIcon={<HighlightIcon />}
        onClick={() => onChange("highlight")}
      >
        {t("annotation.types.highlight")}
      </Button>
      <Button
        size="small"
        variant={type === "fingering" ? "contained" : "outlined"}
        color="inherit"
        startIcon={<FingeringIcon />}
        onClick={() => onChange("fingering")}
      >
        {t("annotation.types.fingering")}
      </Button>
      <Button
        size="small"
        variant={isDrawing ? "contained" : "outlined"}
        color="inherit"
        startIcon={<DrawIcon />}
        onClick={onToggleDrawing}
      >
        {t("score.draw")}
      </Button>
    </Stack>
  );
}
