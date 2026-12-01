/**
 * The player: the score, played back, with a metronome and an A-B loop.
 *
 * The playback comes from the MIDI export of the score; the tempo changes with
 * the transport, so the music gets faster or slower without the pitch moving
 * (F5, F8).
 */

import { Midi } from "@tonejs/midi";
import * as Tone from "tone";
import { useCallback, useEffect, useRef, useState } from "react";

import { fetchScoreExport } from "../services/api";

interface Props {
  scoreId: string;
}

/** How many beats the count-in ticks. */
const COUNT_IN_BEATS = 4;

/** The MIDI note a metronome click uses. */
const CLICK_NOTE = "C5";

export function Player({ scoreId }: Props) {
  const [isPlaying, setIsPlaying] = useState(false);
  const [bpm, setBpm] = useState(90);
  const [useMetronome, setUseMetronome] = useState(true);
  const [loopBars, setLoopBars] = useState<[number, number] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const partRef = useRef<Tone.Part | null>(null);
  const clickRef = useRef<Tone.Loop | null>(null);

  const stop = useCallback(() => {
    partRef.current?.dispose();
    partRef.current = null;
    clickRef.current?.dispose();
    clickRef.current = null;
    Tone.getTransport().stop();
    Tone.getTransport().cancel();
    setIsPlaying(false);
  }, []);

  useEffect(() => stop, [stop]);

  const play = useCallback(async () => {
    setError(null);
    try {
      await Tone.start();
      const bytes = await fetchScoreExport(scoreId, "midi");
      const midi = new Midi(bytes);
      const transport = Tone.getTransport();
      transport.bpm.value = bpm;
      transport.cancel();

      const events = midi.tracks.flatMap((track) =>
        track.notes.map((note) => ({
          time: `${Math.floor(note.time / 4)}:${note.time % 4}`,
          note: `${note.name}`,
          duration: note.duration,
          velocity: note.velocity,
        })),
      );
      const synth = new Tone.PolySynth(Tone.Synth).toDestination();
      const part = new Tone.Part((time, event) => {
        const note = event as { note: string; duration: number };
        synth.triggerAttackRelease(note.note, `${note.duration}`, time);
      }, events).start(useMetronome ? `${COUNT_IN_BEATS}:0:0` : 0);
      // The loop bounds are in transport time, so the count-in shifts them.
      const startOffset = useMetronome ? COUNT_IN_BEATS : 0;
      if (loopBars) {
        part.loop = true;
        part.loopStart = `${loopBars[0] + startOffset}:0:0`;
        part.loopEnd = `${loopBars[1] + startOffset}:0:0`;
      }
      partRef.current = part;

      if (useMetronome) {
        const click = new Tone.Loop((time) => {
          synth.triggerAttackRelease(CLICK_NOTE, "32n", time);
        }, "4n").start(0);
        clickRef.current = click;
      }

      transport.start("+0.1");
      setIsPlaying(true);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : String(reason));
      setIsPlaying(false);
    }
  }, [bpm, loopBars, scoreId, useMetronome]);

  return (
    <div className="player" data-testid="player">
      <div className="player-controls">
        <button type="button" onClick={() => (isPlaying ? stop() : void play())}>
          {isPlaying ? "Stop" : "Play"}
        </button>
        <label>
          Tempo
          <input
            type="number"
            min={30}
            max={240}
            value={bpm}
            onChange={(event) => setBpm(Number(event.target.value))}
          />
        </label>
        <label>
          <input
            type="checkbox"
            checked={useMetronome}
            onChange={(event) => setUseMetronome(event.target.checked)}
          />
          Metronome
        </label>
        <label>
          Loop
          <input
            type="number"
            min={1}
            placeholder="from"
            onChange={(event) => {
              const from = Number(event.target.value);
              setLoopBars((current) => (current ? [from, current[1]] : [from, from + 4]));
            }}
          />
          <input
            type="number"
            min={1}
            placeholder="to"
            onChange={(event) => {
              const to = Number(event.target.value);
              setLoopBars((current) => (current ? [current[0], to] : [1, to]));
            }}
          />
        </label>
      </div>
      {error && <p className="player-error">{error}</p>}
    </div>
  );
}
