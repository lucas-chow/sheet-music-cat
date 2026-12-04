/**
 * The undo stack.
 *
 * Every change to the score is a command; the stack keeps the history and can
 * step back and forth through it (DEV: the command pattern behind the undo and
 * redo of `PROJECT.md` §2.6).
 */

import { useCallback, useMemo, useState } from "react";

/** One state of the score, with the label of the change that produced it. */
export interface Snapshot {
  musicxml: string;
  label: string;
}

/** The stack, and the two commands that move through it. */
export interface History {
  /** The state that is on screen. */
  current: Snapshot | null;
  /** Whether there is something to undo. */
  canUndo: boolean;
  /** Whether there is something to redo. */
  canRedo: boolean;
  /** Record a new state; anything that was undone is dropped. */
  push: (snapshot: Snapshot) => void;
  /** Step back one state. */
  undo: () => void;
  /** Step forward one state. */
  redo: () => void;
  /** Whether the score changed since it was loaded. */
  isDirty: boolean;
}

/** The history of one score. */
export function useHistory(initial: Snapshot | null): History {
  const [past, setPast] = useState<Snapshot[]>([]);
  const [present, setPresent] = useState<Snapshot | null>(initial);
  const [future, setFuture] = useState<Snapshot[]>([]);

  const push = useCallback((snapshot: Snapshot) => {
    setPast((current) => [...current, ...(present ? [present] : [])]);
    setPresent(snapshot);
    setFuture([]);
  }, [present]);

  const undo = useCallback(() => {
    setPast((current) => {
      if (current.length === 0) {
        return current;
      }
      const previous = current[current.length - 1];
      setPresent((now) => {
        if (now) {
          setFuture((later) => [now, ...later]);
        }
        return previous;
      });
      return current.slice(0, -1);
    });
  }, []);

  const redo = useCallback(() => {
    setFuture((current) => {
      if (current.length === 0) {
        return current;
      }
      const [next, ...later] = current;
      setPresent((now) => {
        if (now) {
          setPast((before) => [...before, now]);
        }
        return next;
      });
      return later;
    });
  }, []);

  return useMemo(
    () => ({
      current: present,
      canUndo: past.length > 0,
      canRedo: future.length > 0,
      push,
      undo,
      redo,
      isDirty: past.length > 0,
    }),
    [future, past, present, push, redo, undo],
  );
}
