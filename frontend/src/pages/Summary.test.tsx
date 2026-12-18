import { render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { Summary } from "./Summary";
import * as api from "../services/api";
import type { Summary as SummaryType } from "../types";

vi.mock("../services/api", async (importOriginal) => {
  const actual = await importOriginal<typeof import("../services/api")>();
  return {
    ...actual,
    listSessions: vi.fn(),
    createInterview: vi.fn(),
    getSession: vi.fn(),
    submitAnswer: vi.fn(),
    completeInterview: vi.fn(),
    getSummary: vi.fn(),
  };
});

const summary: SummaryType = {
  session_id: "sess-1",
  overall_score: 74,
  technical_avg: 70,
  behavioural_avg: 80,
  star_averages: { situation: 82, task: 76, action: 80, result: 78 },
  strongest_areas: ["Clear situation setting"],
  improvement_areas: ["Add measurable results"],
  question_scores: [
    {
      question_id: "q-1",
      question_text: "Explain useMemo.",
      category: "technical",
      overall_score: 68,
      duration_seconds: 95,
    },
    {
      question_id: "q-2",
      question_text: "Tell me about leading a project.",
      category: "behavioural",
      overall_score: 80,
      duration_seconds: 130,
    },
  ],
  recommended_topics: ["Revise: error handling in React"],
};

function renderSummary() {
  return render(
    <MemoryRouter initialEntries={["/sessions/sess-1/summary"]}>
      <Routes>
        <Route path="/sessions/:sessionId/summary" element={<Summary />} />
      </Routes>
    </MemoryRouter>
  );
}

describe("Summary", () => {
  beforeEach(() => {
    vi.resetAllMocks();
  });

  it("renders averages, STAR averages, and question scores", async () => {
    vi.mocked(api.getSummary).mockResolvedValue(summary);
    renderSummary();
    expect(await screen.findByText("Interview summary")).toBeInTheDocument();
    expect(screen.getByText("74")).toBeInTheDocument(); // overall
    expect(screen.getByText("70")).toBeInTheDocument(); // technical avg
    expect(screen.getAllByText("80").length).toBeGreaterThan(0); // behavioural avg + question score
    expect(screen.getByText(/S 82 · T 76 · A 80 · R 78/)).toBeInTheDocument();
    expect(screen.getByText("Explain useMemo.")).toBeInTheDocument();
    expect(screen.getByText("Revise: error handling in React")).toBeInTheDocument();
  });

  it("shows an error state when the summary cannot load", async () => {
    vi.mocked(api.getSummary).mockRejectedValue(new Error("nope"));
    renderSummary();
    expect(await screen.findByText(/Evaluation problem/i)).toBeInTheDocument();
  });
});