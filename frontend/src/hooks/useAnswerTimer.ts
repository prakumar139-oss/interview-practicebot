import { useEffect, useRef, useState } from "react";

export interface TimerState {
  elapsedSeconds: number;
  /** Non-blocking suggestion shown at 2 and 4 minutes, or null. */
  suggestion: string | null;
  reset: () => void;
}

export const TWO_MINUTE_SUGGESTION =
  "Your answer is approaching 2 minutes. Try keeping it concise.";
export const FOUR_MINUTE_SUGGESTION =
  "You have been speaking for approximately 4 minutes. Aim for a 2-minute answer.";

/**
 * Elapsed-time timer for the current question.
 * Never auto-submits or clears anything; only reports elapsed seconds and
 * non-blocking suggestions at the 2-minute and 4-minute marks.
 */
export function useAnswerTimer(running: boolean): TimerState {
  const [elapsedSeconds, setElapsedSeconds] = useState(0);
  const intervalRef = useRef<ReturnType<typeof setInterval> | null>(null);

  useEffect(() => {
    if (!running) {
      if (intervalRef.current) clearInterval(intervalRef.current);
      return;
    }
    intervalRef.current = setInterval(() => {
      setElapsedSeconds((s) => s + 1);
    }, 1000);
    return () => {
      if (intervalRef.current) clearInterval(intervalRef.current);
    };
  }, [running]);

  const reset = () => setElapsedSeconds(0);

  let suggestion: string | null = null;
  if (elapsedSeconds >= 240) suggestion = FOUR_MINUTE_SUGGESTION;
  else if (elapsedSeconds >= 120) suggestion = TWO_MINUTE_SUGGESTION;

  return { elapsedSeconds, suggestion, reset };
}

export function formatDuration(totalSeconds: number): string {
  const minutes = Math.floor(totalSeconds / 60);
  const seconds = totalSeconds % 60;
  return `${minutes}:${seconds.toString().padStart(2, "0")}`;
}