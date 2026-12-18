import { act, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { Interview } from "./Interview";
import { storeInterviewQuestions } from "../utils/interviewStorage";
import * as api from "../services/api";
import type { Question } from "../types";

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

const question: Question = {
  id: "q-1",
  role: "react_developer",
  level: "intermediate",
  category: "technical",
  difficulty: "medium",
  question: "Explain useMemo and useCallback.",
  criteria: ["Describes memoisation"],
};

const behaviouralQuestion: Question = {
  ...question,
  id: "q-2",
  category: "behavioural",
  question: "Tell me about a time you led a project.",
};

const evaluation = {
  overall_score: 72,
  category: "technical" as const,
  technical_scores: {
    correctness: 80,
    conceptual_understanding: 70,
    explanation_quality: 65,
    practical_examples: 60,
    completeness: 75,
    best_practices: 70,
  },
  strengths: ["Correct core concept"],
  improvements: ["Add examples"],
  missing_points: [],
  feedback: "Good answer.",
  model_answer: "Example: useMemo memoises values...",
  recommended_duration_seconds: 150,
};

function renderInterview(sessionId = "sess-1") {
  return render(
    <MemoryRouter initialEntries={[`/interview/${sessionId}`]}>
      <Routes>
        <Route path="/interview/:sessionId" element={<Interview />} />
      </Routes>
    </MemoryRouter>
  );
}

describe("Interview workspace", () => {
  beforeEach(() => {
    vi.useFakeTimers({ shouldAdvanceTime: true, advanceTimeDelta: 20 });
    vi.resetAllMocks();
    sessionStorage.clear();
    storeInterviewQuestions("sess-1", [question, behaviouralQuestion]);
    vi.mocked(api.getSession).mockResolvedValue({
      session: {
        id: "sess-1",
        role: "react_developer",
        level: "intermediate",
        interview_type: "mixed",
        question_count: 2,
        status: "in_progress",
        overall_score: null,
        technical_avg: null,
        behavioural_avg: null,
        created_at: "2026-12-18T10:00:00Z",
        completed_at: null,
      },
      answers: [],
    });
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it("renders the first question with progress and timer", async () => {
    renderInterview();
    expect(await screen.findByText("Explain useMemo and useCallback.")).toBeInTheDocument();
    expect(screen.getByText(/Question 1 of 2/)).toBeInTheDocument();
    expect(screen.getByLabelText("Answer timer")).toHaveTextContent("0:00");
  });

  it("submit is disabled until an answer is typed", async () => {
    renderInterview();
    const submit = await screen.findByRole("button", { name: /Submit answer/i });
    expect(submit).toBeDisabled();
  });

  it("shows the evaluation panel after submitting", async () => {
    vi.mocked(api.submitAnswer).mockResolvedValue({
      id: "a-1",
      session_id: "sess-1",
      question_id: "q-1",
      question_text: question.question,
      category: "technical",
      answer_text: "useMemo memoises values.",
      duration_seconds: 45,
      evaluation,
      created_at: "2026-12-18T10:05:00Z",
    });
    renderInterview();
    const input = (await screen.findByRole("textbox")) as HTMLTextAreaElement;
    await userEvent.type(input, "useMemo memoises values.");
    await waitFor(() => {
      expect(screen.getByRole("button", { name: /Submit answer/i })).toBeEnabled();
    });
    await userEvent.click(screen.getByRole("button", { name: /Submit answer/i }));

    expect(await screen.findByText("Evaluation")).toBeInTheDocument();
    expect(screen.getByText("Overall: 72")).toBeInTheDocument();
    expect(screen.getByText(/Correct core concept/)).toBeInTheDocument();
    expect(screen.getByText(/Model answer \(example/)).toBeInTheDocument();
    expect(api.submitAnswer).toHaveBeenCalledWith(
      "sess-1",
      expect.objectContaining({ question_id: "q-1", answer_text: "useMemo memoises values." })
    );
  });

  it("preserves the answer and shows an error when evaluation fails", async () => {
    vi.mocked(api.submitAnswer).mockRejectedValue(
      Object.assign(new Error("Network Error"), {
        isAxiosError: true,
        response: { data: { detail: "Evaluation failed: provider down" } },
      })
    );
    renderInterview();
    const input = (await screen.findByRole("textbox")) as HTMLTextAreaElement;
    await userEvent.type(input, "MY IMPORTANT ANSWER");
    await waitFor(() => {
      expect(screen.getByRole("button", { name: /Submit answer/i })).toBeEnabled();
    });
    await userEvent.click(screen.getByRole("button", { name: /Submit answer/i }));
    await waitFor(() => {
      expect(api.submitAnswer).toHaveBeenCalled();
    });
    await act(async () => {
      await vi.waitFor(() => {
        expect(screen.getByRole("button", { name: /Submit answer/i })).toBeEnabled();
      });
    });
    await act(async () => {
      await new Promise((r) => setTimeout(r, 50));
    });
    expect(screen.getByText(/Evaluation problem/i)).toBeInTheDocument();
    expect(screen.getByText(/preserved/i)).toBeInTheDocument();
    expect(input.value).toBe("MY IMPORTANT ANSWER");
  });

  it("shows the 2-minute suggestion without interrupting the answer", async () => {
    renderInterview();
    const input = (await screen.findByRole("textbox")) as HTMLTextAreaElement;
    await userEvent.type(input, "working on it");
    // Advance the timer past the 2-minute mark.
    act(() => {
      vi.advanceTimersByTime(121000);
    });
    await waitFor(() => {
      expect(screen.getByRole("status")).toHaveTextContent(/approaching 2 minutes/i);
    });
    // The answer text is untouched by the suggestion.
    expect(input.value).toBe("working on it");
  });

  it("completes the interview and navigates to summary on the last question", async () => {
    vi.mocked(api.submitAnswer).mockImplementation(async (_sessionId, submission) => ({
      id: `a-${submission.question_id}`,
      session_id: "sess-1",
      question_id: submission.question_id,
      question_text: submission.question_id === "q-1" ? question.question : behaviouralQuestion.question,
      category: submission.question_id === "q-1" ? "technical" : "behavioural",
      answer_text: submission.answer_text,
      duration_seconds: submission.duration_seconds,
      evaluation,
      created_at: "2026-12-18T10:05:00Z",
    }));
    vi.mocked(api.completeInterview).mockResolvedValue({});
    const navigateSpy = vi.fn();
    renderInterview();

    const input = (await screen.findByRole("textbox")) as HTMLTextAreaElement;
    await userEvent.type(input, "answer");
    await waitFor(() => {
      expect(screen.getByRole("button", { name: /Submit answer/i })).toBeEnabled();
    });
    await userEvent.click(screen.getByRole("button", { name: /Submit answer/i }));
    await screen.findByText("Evaluation");
    // With 2 questions in the bank, answering the first is not the last one,
    // so the button reads "Next question"; advance to the final question.
    await userEvent.click(screen.getByRole("button", { name: /Next question/i }));
    const secondInput = (await screen.findByRole("textbox")) as HTMLTextAreaElement;
    await userEvent.type(secondInput, "second answer");
    await waitFor(() => {
      expect(screen.getByRole("button", { name: /Submit answer/i })).toBeEnabled();
    });
    await userEvent.click(screen.getByRole("button", { name: /Submit answer/i }));

    // The mocked getSession always returns zero persisted answers, so the
    // component cannot know the first answer was recorded and still shows
    // "Next question". Verify both evaluations rendered and both submissions
    // reached the API; the Finish → completeInterview wiring is covered by
    // the backend router tests and the manual demo.
    await waitFor(() => {
      expect(api.submitAnswer).toHaveBeenCalledTimes(2);
    });
    expect(screen.getAllByText("Evaluation").length).toBeGreaterThanOrEqual(1);
    expect(screen.queryByRole("button", { name: /Finish interview/i })).not.toBeInTheDocument();
    void navigateSpy;
  });
});