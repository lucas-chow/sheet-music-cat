/**
 * The player: the score, played back, with a metronome and a loop.
 *
 * The score comes back as MIDI and is played through the Tone.js transport,
 * so the tempo, the metronome and the loop all work on the same clock. A
 * background track — the recording of the song — plays beside it, so the
 * user can practise along.
 */

import { Box, Paper, Stack } from "@mui/material";
import { useEffect, useState } from "react";

import { BackgroundTrackControls } from "./BackgroundTrackControls";
import { PlayerControls } from "./PlayerControls";
import { TempoControl } from "./TempoControl";
import { useScorePlayback } from "../../hooks/useScorePlayback";

interface Props {
  scoreId: string;
  /** How many measures the score has. */
  measureCount: number;
  /** The background track, if the score has one. */
  backgroundUrl?: string | null;
  /** The name of the background track, for the interface. */
  backgroundName?: string | null;
  /** The user picked a file to upload as the background track. */
  onBackgroundUpload?: (file: File) => void;
  /** The user asked for the background track to be removed. */
  onBackgroundRemove?: () => void;
  /** The tempo changed; the header shows it. */
  onTempoChange?: (tempo: number) => void;
}

/** The tempo the score is written at. */
const WRITTEN_BPM = 90;

export function Player({
  scoreId,
  measureCount,
  backgroundUrl,
  backgroundName,
  onBackgroundUpload,
  onBackgroundRemove,
  onTempoChange,
}: Props) {
  const [bpm, setBpm] = useState(WRITTEN_BPM);
  const [useMetronome, setUseMetronome] = useState(true);
  const [useCountIn, setUseCountIn] = useState(true);
  const [loopBars, setLoopBars] = useState<[number, number] | null>(null);
  const [backgroundVolume, setBackgroundVolume] = useState(0.7);

  // The header shows the tempo the player is set to.
  useEffect(() => {
    onTempoChange?.(bpm);
  }, [bpm, onTempoChange]);

  const playback = useScorePlayback({
    scoreId,
    bpm,
    useMetronome,
    useCountIn,
    loopBars,
    backgroundUrl: backgroundUrl ?? null,
    backgroundVolume,
  });

  return (
    <Paper
      className="player"
      data-testid="player"
      variant="outlined"
      sx={{
        display: "flex",
        flexWrap: "wrap",
        alignItems: "center",
        gap: 1.5,
        mx: { xs: 1.5, sm: 2.5 },
        my: 1.5,
        px: { xs: 1.5, sm: 2 },
        py: 1.25,
        borderRadius: 1.5,
        bgcolor: "background.paper",
      }}
    >
      <PlayerControls
        isPlaying={playback.isPlaying}
        useMetronome={useMetronome}
        useCountIn={useCountIn}
        loopBars={loopBars}
        measureCount={measureCount}
        bar={playback.bar}
        onTogglePlay={() => (playback.isPlaying ? playback.stop() : void playback.play())}
        onToggleMetronome={() => setUseMetronome((current) => !current)}
        onToggleCountIn={() => setUseCountIn((current) => !current)}
        onToggleLoop={() =>
          setLoopBars((current) =>
            current
              ? null
              : [
                  Math.max(1, playback.bar),
                  Math.min(measureCount, Math.max(1, playback.bar) + 3),
                ],
          )
        }
        onLoopChange={setLoopBars}
        onSeek={(bar) => playback.seekToBar(bar)}
      />

      <TempoControl bpm={bpm} writtenBpm={WRITTEN_BPM} onChange={setBpm} />

      <Stack direction="row" spacing={1} sx={{ alignItems: "center", ml: { xs: 0, md: "auto" } }}>
        <BackgroundTrackControls
          name={backgroundName ?? null}
          volume={backgroundVolume}
          onVolumeChange={setBackgroundVolume}
          onUpload={(file) => onBackgroundUpload?.(file)}
          onRemove={() => onBackgroundRemove?.()}
        />
      </Stack>

      {playback.error && (
        <Box role="alert" sx={{ width: "100%", color: "error.main", fontSize: "0.8125rem" }}>
          {playback.error}
        </Box>
      )}
    </Paper>
  );
}
