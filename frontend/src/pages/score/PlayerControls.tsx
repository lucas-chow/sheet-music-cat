/**
 * The transport controls of the player: play, the metronome and the loop.
 *
 * They sit together, so they are one part — the player passes them what
 * they need and they draw themselves.
 */

import { Box, IconButton, Slider, Stack, Tooltip, Typography } from "@mui/material";

import { useI18n } from "../../contexts/I18nContext";
import { LoopIcon, MetronomeIcon, PlayIcon, StopIcon } from "../../components/icons";

interface Props {
  /** The score is playing. */
  isPlaying: boolean;
  /** The metronome clicks with the beat. */
  useMetronome: boolean;
  /** The loop starts at this bar, and ends at that one. */
  loopBars: [number, number] | null;
  /** How many measures the score has. */
  measureCount: number;
  /** Start or stop the playback. */
  onTogglePlay: () => void;
  /** Turn the metronome on or off. */
  onToggleMetronome: () => void;
  /** The loop moved. */
  onLoopChange: (bars: [number, number]) => void;
}

/** The transport controls of the player. */
export function PlayerControls({
  isPlaying,
  useMetronome,
  loopBars,
  measureCount,
  onTogglePlay,
  onToggleMetronome,
  onLoopChange,
}: Props) {
  const { t } = useI18n();
  const lastBar = Math.max(1, measureCount);

  return (
    <Stack direction="row" spacing={0.5} sx={{ alignItems: "center" }}>
      <Tooltip title={isPlaying ? t("player.stop") : t("player.play")}>
        <IconButton
          color="primary"
          onClick={onTogglePlay}
          aria-label={isPlaying ? t("player.stop") : t("player.play")}
        >
          {isPlaying ? <StopIcon /> : <PlayIcon />}
        </IconButton>
      </Tooltip>

      <Tooltip title={t("player.metronome")}>
        <IconButton
          color={useMetronome ? "primary" : "default"}
          onClick={onToggleMetronome}
          aria-label={t("player.metronome")}
          aria-pressed={useMetronome}
        >
          <MetronomeIcon />
        </IconButton>
      </Tooltip>

      <LoopIcon sx={{ color: "text.disabled" }} />
      <Typography variant="body2" color="text.secondary">
        {t("player.loop")}
      </Typography>

      <Typography variant="caption" color="text.secondary">
        {t("player.loopFrom")}
      </Typography>
      <Box sx={{ width: "3.5rem" }}>
        <Slider
          size="small"
          value={loopBars?.[0] ?? 1}
          min={1}
          max={lastBar}
          onChange={(_event, value) => {
            const from = Array.isArray(value) ? value[0] : value;
            onLoopChange(loopBars ? [from, loopBars[1]] : [from, from + 3]);
          }}
          aria-label={t("player.loopFrom")}
        />
      </Box>

      <Typography variant="caption" color="text.secondary">
        {t("player.loopTo")}
      </Typography>
      <Box sx={{ width: "3.5rem" }}>
        <Slider
          size="small"
          value={loopBars?.[1] ?? Math.max(4, measureCount)}
          min={1}
          max={lastBar}
          onChange={(_event, value) => {
            const to = Array.isArray(value) ? value[0] : value;
            onLoopChange(loopBars ? [loopBars[0], to] : [1, to]);
          }}
          aria-label={t("player.loopTo")}
        />
      </Box>
    </Stack>
  );
}
