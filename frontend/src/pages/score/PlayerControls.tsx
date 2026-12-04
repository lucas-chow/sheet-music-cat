/**
 * The transport of the player.
 *
 * The play button, where the music is, the metronome, the count-in and the
 * loop sit together, so they are one part — the player passes them what they
 * need and they draw themselves.
 */

import { Box, Button, IconButton, Slider, Stack, Tooltip, Typography } from "@mui/material";

import { useI18n } from "../../contexts/I18nContext";
import { LoopIcon, MetronomeIcon, PlayIcon, StopIcon } from "../../components/icons";

interface Props {
  /** The score is playing. */
  isPlaying: boolean;
  /** The metronome clicks with the beat. */
  useMetronome: boolean;
  /** The count-in ticks before the music starts. */
  useCountIn: boolean;
  /** The loop runs from this bar to that one. */
  loopBars: [number, number] | null;
  /** How many measures the score has. */
  measureCount: number;
  /** The bar the music is at. */
  bar: number;
  /** Start or stop the playback. */
  onTogglePlay: () => void;
  /** Turn the metronome on or off. */
  onToggleMetronome: () => void;
  /** Turn the count-in on or off. */
  onToggleCountIn: () => void;
  /** Turn the loop on or off. */
  onToggleLoop: () => void;
  /** The loop moved. */
  onLoopChange: (bars: [number, number]) => void;
  /** The user moved to another bar. */
  onSeek: (bar: number) => void;
}

/** The transport of the player. */
export function PlayerControls({
  isPlaying,
  useMetronome,
  useCountIn,
  loopBars,
  measureCount,
  bar,
  onTogglePlay,
  onToggleMetronome,
  onToggleCountIn,
  onToggleLoop,
  onLoopChange,
  onSeek,
}: Props) {
  const { t } = useI18n();
  const lastBar = Math.max(1, measureCount);

  return (
    <Stack spacing={1} sx={{ width: "100%" }}>
      <Stack direction="row" spacing={1} sx={{ alignItems: "center" }}>
        <Tooltip title={t("player.previousBar")}>
          <IconButton
            size="small"
            onClick={() => onSeek(Math.max(1, bar - 1))}
            aria-label={t("player.previousBar")}
            sx={{ borderRadius: 1, border: "1px solid", borderColor: "divider" }}
          >
            <Box component="span" sx={{ fontSize: "0.8rem", lineHeight: 1 }}>
              ◀◀
            </Box>
          </IconButton>
        </Tooltip>

        <IconButton
          color="primary"
          onClick={onTogglePlay}
          aria-label={isPlaying ? t("player.stop") : t("player.play")}
          sx={{
            width: 44,
            height: 44,
            bgcolor: "primary.main",
            color: "primary.contrastText",
            "&:hover": { bgcolor: "primary.dark" },
          }}
        >
          {isPlaying ? <StopIcon /> : <PlayIcon />}
        </IconButton>

        <Box sx={{ minWidth: "6.5rem" }}>
          <Typography variant="body2" sx={{ fontWeight: 600, lineHeight: 1.2 }}>
            {t("player.bar", { bar })}
          </Typography>
          <Typography variant="caption" color="text.secondary">
            {t("player.ofBars", { count: lastBar })}
          </Typography>
        </Box>

        <Box sx={{ flexGrow: 1, minWidth: 80, px: 1 }}>
          <Slider
            size="small"
            value={Math.min(Math.max(bar, 1), lastBar)}
            min={1}
            max={lastBar}
            onChange={(_event, value) => onSeek(Array.isArray(value) ? value[0] : value)}
            aria-label={t("player.position")}
          />
        </Box>
      </Stack>

      <Stack direction="row" spacing={1} sx={{ alignItems: "center", flexWrap: "wrap" }}>
        <Button
          size="small"
          color="inherit"
          variant={useMetronome ? "outlined" : "text"}
          startIcon={<MetronomeIcon />}
          onClick={onToggleMetronome}
          aria-pressed={useMetronome}
          sx={useMetronome ? { borderColor: "primary.main", color: "primary.main" } : undefined}
        >
          {t("player.metronome")}
        </Button>
        <Button
          size="small"
          color="inherit"
          variant={useCountIn ? "outlined" : "text"}
          onClick={onToggleCountIn}
          aria-pressed={useCountIn}
          sx={useCountIn ? { borderColor: "primary.main", color: "primary.main" } : undefined}
        >
          {t("player.countIn")}
        </Button>
        <Button
          size="small"
          color="inherit"
          variant={loopBars ? "outlined" : "text"}
          startIcon={<LoopIcon />}
          onClick={onToggleLoop}
          aria-pressed={Boolean(loopBars)}
          sx={loopBars ? { borderColor: "primary.main", color: "primary.main" } : undefined}
        >
          {t("player.loop")}
        </Button>

        {loopBars && (
          <>
            <Typography variant="caption" color="text.secondary">
              {t("player.loopFrom")}
            </Typography>
            <Box sx={{ width: "3.5rem" }}>
              <Slider
                size="small"
                value={loopBars[0]}
                min={1}
                max={lastBar}
                onChange={(_event, value) => {
                  const from = Array.isArray(value) ? value[0] : value;
                  onLoopChange([from, loopBars[1]]);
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
                value={loopBars[1]}
                min={1}
                max={lastBar}
                onChange={(_event, value) => {
                  const to = Array.isArray(value) ? value[0] : value;
                  onLoopChange([loopBars[0], to]);
                }}
                aria-label={t("player.loopTo")}
              />
            </Box>
          </>
        )}
      </Stack>
    </Stack>
  );
}
