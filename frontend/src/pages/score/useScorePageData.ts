/**
 * The data of the score page.
 *
 * The score, its lyrics, its annotations and its background track all come
 * from the server, so they are fetched together here — the page only draws
 * what they hold.
 */

import { useEffect, useState } from "react";

import type { AnnotationOut, LyricOut, ScoreDetailOut } from "../../api/schema";
import { fetchAnnotations, fetchLyrics, fetchTrack, trackAudioUrl } from "../../services/api";
import { useScore } from "../../hooks/useScores";

interface Options {
  /** The score being opened. */
  scoreId: string | undefined;
}

export function useScorePageData({ scoreId }: Options) {
  const { data, isLoading, error } = useScore(scoreId);
  const [edited, setEdited] = useState<{ id: string; score: ScoreDetailOut | null }>({
    id: "",
    score: null,
  });
  const [annotations, setAnnotations] = useState<AnnotationOut[]>([]);
  const [lyrics, setLyrics] = useState<LyricOut[]>([]);
  const [track, setTrack] = useState<{ name: string; url: string } | null>(null);

  // A score the user has just edited wins over the one the server sent.
  const score = edited.id === scoreId ? edited.score : (data?.score ?? null);

  useEffect(() => {
    if (!scoreId) {
      return;
    }
    fetchAnnotations(scoreId).then(setAnnotations).catch(() => setAnnotations([]));
    fetchLyrics(scoreId).then(setLyrics).catch(() => setLyrics([]));
    fetchTrack(scoreId)
      .then((found) => setTrack({ name: found.filename, url: trackAudioUrl(scoreId) }))
      .catch(() => setTrack(null));
  }, [scoreId]);

  return {
    score,
    numbered: data?.numbered ?? null,
    isLoading,
    error,
    annotations,
    lyrics,
    track,
    setLyrics,
    setTrack,
    setEdited,
    addAnnotation: (created: AnnotationOut) =>
      setAnnotations((current) => [...current, created]),
    removeAnnotations: (removed: { id: string }[]) => {
      const gone = new Set(removed.map((annotation) => annotation.id));
      setAnnotations((current) => current.filter((annotation) => !gone.has(annotation.id)));
    },
  };
}
