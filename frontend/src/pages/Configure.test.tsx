import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { Configure } from "./Configure";
import * as api from "../services/api";
import * as interviewStorage from "../utils/interviewStorage";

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
vi.mock("../utils/interviewStorage", () => ({
  storeInterviewQuestions: vi.fn(),
  loadInterviewQuestions: vi.fn(() => null),
}));

function renderConfigure() {
  return render(
    <MemoryRouter>
      <Configure />
    </MemoryRouter>
  );
}

describe("Configure", () => {
  beforeEach(() => {
    vi.resetAllMocks();
  });

  it("renders all configuration controls with defaults", () => {
    renderConfigure();
    expect(screen.getByText(/Configure your interview/i)).toBeInTheDocument();
    // Role select shows the default
    expect(screen.getByText("React Developer")).toBeInTheDocument();
    expect(screen.getByText("Intermediate (3–5 years)")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Mixed" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "5" })).toBeInTheDocument();
  });

  it("submits the selected configuration and navigates to the interview", async () => {
    vi.mocked(api.createInterview).mockResolvedValue({
      session_id: "sess-1",
      questions: [],
    });
    renderConfigure();

    await userEvent.click(screen.getByRole("button", { name: "Start interview" }));

    await waitFor(() => {
      expect(api.createInterview).toHaveBeenCalledWith({
        role: "react_developer",
        level: "intermediate",
        interview_type: "mixed",
        question_count: 5,
      });
    });
    expect(interviewStorage.storeInterviewQuestions).toHaveBeenCalledWith("sess-1", []);
  });

  it("shows an error when the backend rejects the configuration", async () => {
    vi.mocked(api.createInterview).mockRejectedValue(
      new Error("Request failed with status code 422")
    );
    renderConfigure();
    await userEvent.click(screen.getByRole("button", { name: "Start interview" }));
    expect(await screen.findByText(/Evaluation problem/i)).toBeInTheDocument();
  });

  it("lets the user change the question count", async () => {
    vi.mocked(api.createInterview).mockResolvedValue({
      session_id: "sess-2",
      questions: [],
    });
    renderConfigure();
    await userEvent.click(screen.getByRole("button", { name: "15" }));
    await userEvent.click(screen.getByRole("button", { name: "Start interview" }));
    await waitFor(() => {
      expect(api.createInterview).toHaveBeenCalledWith(
        expect.objectContaining({ question_count: 15 })
      );
    });
  });
});