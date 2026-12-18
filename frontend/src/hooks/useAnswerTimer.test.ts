import { act, renderHook } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import {
  FOUR_MINUTE_SUGGESTION,
  TWO_MINUTE_SUGGESTION,
  formatDuration,
  useAnswerTimer,
} from "./useAnswerTimer";

describe("useAnswerTimer", () => {
  beforeEach(() => {
    vi.useFakeTimers();
  });
  afterEach(() => {
    vi.useRealTimers();
  });

  it("counts elapsed seconds while running", () => {
    const { result } = renderHook(() => useAnswerTimer(true));
    act(() => {
      vi.advanceTimersByTime(5000);
    });
    expect(result.current.elapsedSeconds).toBe(5);
  });

  it("does not tick while paused", () => {
    const { result } = renderHook(() => useAnswerTimer(false));
    act(() => {
      vi.advanceTimersByTime(10000);
    });
    expect(result.current.elapsedSeconds).toBe(0);
  });

  it("shows the 2-minute suggestion at 120s", () => {
    const { result } = renderHook(() => useAnswerTimer(true));
    act(() => {
      vi.advanceTimersByTime(120000);
    });
    expect(result.current.suggestion).toBe(TWO_MINUTE_SUGGESTION);
  });

  it("shows the 4-minute suggestion at 240s", () => {
    const { result } = renderHook(() => useAnswerTimer(true));
    act(() => {
      vi.advanceTimersByTime(240000);
    });
    expect(result.current.suggestion).toBe(FOUR_MINUTE_SUGGESTION);
  });

  it("has no suggestion before 2 minutes", () => {
    const { result } = renderHook(() => useAnswerTimer(true));
    act(() => {
      vi.advanceTimersByTime(119000);
    });
    expect(result.current.suggestion).toBeNull();
  });

  it("reset returns to zero", () => {
    const { result } = renderHook(() => useAnswerTimer(true));
    act(() => {
      vi.advanceTimersByTime(30000);
    });
    act(() => {
      result.current.reset();
    });
    expect(result.current.elapsedSeconds).toBe(0);
  });
});

describe("formatDuration", () => {
  it("formats seconds as m:ss", () => {
    expect(formatDuration(0)).toBe("0:00");
    expect(formatDuration(65)).toBe("1:05");
    expect(formatDuration(245)).toBe("4:05");
  });
});