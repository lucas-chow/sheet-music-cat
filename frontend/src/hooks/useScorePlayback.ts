/**
 * The playback of a score.
 *
 * The score comes back as MIDI and is played through the Tone.js transport,
 * so the tempo, the metronome and the loop all work on the same clock.
 * A background track plays beside it, through the same transport.
 */

import { Midi } from "@tonejs/midi";
import * as Tone from "tone";
import { useCallback, useEffect, useRef, useState } from "react";

import { fetchScoreExport } from "../services/api";

/** How many beats the count-in ticks. */
const COUNT_IN_BEATS = 4;

/** The MIDI note a metronome click uses. */
const CLICK_NOTE = "C5";

interface Options {
  /** The score being played. */
  scoreId: string;
  /** The tempo, in beats per minute. */
  bpm: number;
  /** The metronome clicks with the beat. */
  useMetronome: boolean;
  /** The count-in ticks before the music starts. */
  useCountIn: boolean;
  /** The loop runs from this bar to that one. */
  loopBars: [number, number] | null;
  /** The background track, if the score has one. */
  backgroundUrl: string | null;
  /** The volume of the background track. */
  backgroundVolume: number;
}

/** What the player can do, and what it knows. */
export function useScorePlayback(options: Options) {
  const {
    scoreId,
    bpm,
    useMetronome,
    useCountIn,
    loopBars,
    backgroundUrl,
    backgroundVolume,
  } = options;
  const [isPlaying, setIsPlaying] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [bar, setBar] = useState(1);
  const beatsPerBarRef = useRef(4);
  const partRef = useRef<Tone.Part | null>(null);
  const clickRef = useRef<Tone.Loop | null>(null);
  const backgroundRef = useRef<Tone.Player | null>(null);
  const gainRef = useRef<Tone.Gain | null>(null);

  const stop = useCallback(() => {
    partRef.current?.dispose();
    partRef.current = null;
    clickRef.current?.dispose();
    clickRef.current = null;
    backgroundRef.current?.dispose();
    backgroundRef.current = null;
    gainRef.current?.dispose();
    gainRef.current = null;
    Tone.getTransport().stop();
    Tone.getTransport().cancel();
    setIsPlaying(false);
  }, []);

  useEffect(() => stop, [stop]);

  // The transport is the clock: the bar the music is at is read from it.
  useEffect(() => {
    if (!isPlaying) {
      return;
    }
    let frame = 0;
    const follow = () => {
      const transport = Tone.getTransport();
      const seconds = transport.seconds;
      const beats = (seconds * transport.bpm.value) / 60;
      setBar(Math.floor(beats / beatsPerBarRef.current) + 1);
      frame = requestAnimationFrame(follow);
    };
    frame = requestAnimationFrame(follow);
    return () => cancelAnimationFrame(frame);
  }, [isPlaying]);

  const seekToBar = useCallback((target: number) => {
    const transport = Tone.getTransport();
    const seconds = ((target - 1) * beatsPerBarRef.current * 60) / transport.bpm.value;
    transport.seconds = Math.max(0, seconds);
    setBar(target);
  }, []);

  // The background track follows the volume the user chose.
  useEffect(() => {
    if (gainRef.current) {
      gainRef.current.gain.value = backgroundVolume;
    }
  }, [backgroundVolume]);

  const play = useCallback(async () => {
    setError(null);
    try {
      await Tone.start();
      const bytes = await fetchScoreExport(scoreId, "midi");
      const midi = new Midi(bytes);
      // The package types the time signature loosely; it reads "4/4".
      const meter = String(midi.header.timeSignatures[0]?.timeSignature ?? "4/4");
      beatsPerBarRef.current = Number(meter.split("/")[0]) || 4;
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
      const startOffset = useCountIn ? COUNT_IN_BEATS : 0;
      const part = new Tone.Part((time, event) => {
        const note = event as { note: string; duration: number };
        synth.triggerAttackRelease(note.note, `${note.duration}`, time);
      }, events).start(startOffset === 0 ? 0 : `${startOffset}:0:0`);

      // The loop is in the bars of the piece, so the count-in shifts it.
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

      // The background track plays beside the score, from the top of the
      // piece, and repeats when it is shorter than the piece.
      if (backgroundUrl) {
        const gain = new Tone.Gain(backgroundVolume).toDestination();
        gainRef.current = gain;
        const player = new Tone.Player({
          url: backgroundUrl,
          onload: () => {
            player.loop = true;
            player.start(0);
          },
        }).connect(gain);
        backgroundRef.current = player;
      }

      transport.start("+0.1");
      setIsPlaying(true);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : String(reason));
      setIsPlaying(false);
    }
  }, [backgroundUrl, backgroundVolume, bpm, loopBars, scoreId, useCountIn, useMetronome]);

  return { isPlaying, error, bar, play, stop, seekToBar };
}
