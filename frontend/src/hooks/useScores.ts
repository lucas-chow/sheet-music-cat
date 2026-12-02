/** The hooks that fetch from the API. One shape for all of them (DEV-UI-11). */

import { useCallback, useEffect, useRef, useState } from "react";

import type { NumberedScoreOut, Page_ScoreOut_, ScoreDetailOut } from "../api/schema";
import { fetchNumberedScore, fetchScore, fetchScores } from "../services/api";

/** The state of a request. */
export interface RequestState<T> {
  data: T | null;
  isLoading: boolean;
  error: string | null;
}

interface Result<T> {
  key: string;
  data: T | null;
  error: string | null;
}

/**
 * Run a request whenever the key changes.
 *
 * The loading state is derived from the key, not set inside the effect: the
 * result belongs to the request that is running, not to the last one that
 * finished.
 */
function useRequest<T>(key: string, run: () => Promise<T>): RequestState<T> {
  const [result, setResult] = useState<Result<T> | null>(null);
  const runRef = useRef(run);
  useEffect(() => {
    runRef.current = run;
  }, [run]);

  useEffect(() => {
    let current = true;
    runRef.current()
      .then((data) => {
        if (current) {
          setResult({ key, data, error: null });
        }
      })
      .catch((reason: unknown) => {
        if (current) {
          setResult({
            key,
            data: null,
            error: reason instanceof Error ? reason.message : String(reason),
          });
        }
      });
    return () => {
      current = false;
    };
  }, [key]);

  const isCurrent = result?.key === key;
  return {
    data: isCurrent ? (result?.data ?? null) : null,
    isLoading: !isCurrent,
    error: isCurrent ? (result?.error ?? null) : null,
  };
}

/** One page of the score library. */
export function useScores(page = 1): RequestState<Page_ScoreOut_> & { reload: () => void } {
  const [reloadCount, setReloadCount] = useState(0);
  const reload = useCallback(() => setReloadCount((count) => count + 1), []);
  const state = useRequest<Page_ScoreOut_>(`scores:${page}:${reloadCount}`, () =>
    fetchScores(page),
  );
  return { ...state, reload };
}

/** One score, with its numbered notation. */
export function useScore(
  scoreId: string | undefined,
): RequestState<{ score: ScoreDetailOut; numbered: NumberedScoreOut | null }> {
  const run = useCallback(async () => {
    if (!scoreId) {
      throw new Error("No score was asked for");
    }
    const [score, numbered] = await Promise.all([
      fetchScore(scoreId),
      fetchNumberedScore(scoreId).catch(() => null),
    ]);
    return { score, numbered };
  }, [scoreId]);
  return useRequest(`score:${scoreId ?? ""}`, run);
}
