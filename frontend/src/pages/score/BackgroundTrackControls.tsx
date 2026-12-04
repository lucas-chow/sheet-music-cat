/**
 * The background track: the recording the user practises against.
 *
 * The track is uploaded beside the score and played at the same time as
 * the score itself, so the two can be heard together.
 */

import { Button, Slider, Stack, Typography } from "@mui/material";

import { useI18n } from "../../contexts/I18nContext";
import { UploadIcon, VolumeIcon } from "../../components/icons";

interface Props {
  /** The name of the track, if the score has one. */
  name: string | null;
  /** The volume, from zero to one. */
  volume: number;
  /** Change the volume. */
  onVolumeChange: (volume: number) => void;
  /** The user picked a file to upload. */
  onUpload: (file: File) => void;
  /** The user asked for the track to be removed. */
  onRemove: () => void;
}

/** The upload, the name and the volume of the background track. */
export function BackgroundTrackControls({ name, volume, onVolumeChange, onUpload, onRemove }: Props) {
  const { t } = useI18n();

  return (
    <Stack direction="row" spacing={1} sx={{ alignItems: "center" }}>
      {name && (
        <>
          <VolumeIcon sx={{ color: "text.disabled" }} />
          <Slider
            size="small"
            value={volume}
            onChange={(_event, value) => onVolumeChange(value as number)}
            min={0}
            max={1}
            step={0.05}
            aria-label={t("player.backgroundVolume")}
            sx={{ width: "6rem" }}
          />
        </>
      )}

      <Typography variant="body2" color="text.secondary" sx={{ maxWidth: "12rem" }}>
        {name ?? t("player.backgroundNone")}
      </Typography>

      <Button size="small" variant="outlined" component="label" startIcon={<UploadIcon />}>
        {name ? t("player.backgroundReplace") : t("player.backgroundUpload")}
        {/* The browser's own file picker: MUI has none, so the input is
            hidden inside the button (see the DEV-UI-03 override). */}
        <input
          hidden
          type="file"
          accept="audio/mpeg,audio/mp4,audio/wav,audio/ogg"
          onChange={(event) => {
            const file = event.target.files?.[0];
            if (file) {
              onUpload(file);
            }
            event.target.value = "";
          }}
        />
      </Button>

      {name && (
        <Button size="small" color="error" onClick={onRemove}>
          {t("player.backgroundRemove")}
        </Button>
      )}
    </Stack>
  );
}
