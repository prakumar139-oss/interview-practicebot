import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { Dashboard } from "./Dashboard";
import * as api from "../services/api";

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

const sessionsPayload = {
  sessions: [
    {
      id: "s1",
      role: "react_developer",
      level: "intermediate",
      interview_type: "mixed",
      question_count: 5,
      status: "completed",
      overall_score: 78,
      technical_avg: 80,
      behavioural_avg: 74,
      created_at: "2026-12-18T10:00:00Z",
      completed_at: "2026-12-18T10:30:00Z",
    },
  ],
  stats: {
    total_sessions: 1,
    completed_sessions: 1,
    average_overall_score: 78,
    best_score: 78,
  },
};

function renderDashboard() {
  return render(
    <MemoryRouter>
      <Dashboard />
    </MemoryRouter>
  );
}

describe("Dashboard", () => {
  beforeEach(() => {
    vi.resetAllMocks();
  });

  it("shows welcome and start action", async () => {
    vi.mocked(api.listSessions).mockResolvedValue(sessionsPayload);
    renderDashboard();
    expect(
      await screen.findByText(/Welcome to Interview Practice Bot/i)
    ).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: /Start New Interview/i })
    ).toBeInTheDocument();
  });

  it("lists available roles", async () => {
    vi.mocked(api.listSessions).mockResolvedValue(sessionsPayload);
    renderDashboard();
    expect(await screen.findByText("React Developer")).toBeInTheDocument();
    expect(screen.getByText("Node.js Developer")).toBeInTheDocument();
  });

  it("shows real session stats and previous sessions", async () => {
    vi.mocked(api.listSessions).mockResolvedValue(sessionsPayload);
    renderDashboard();
    expect(await screen.findByText("React Developer · Intermediate (3–5 years)")).toBeInTheDocument();
    expect(screen.getByText("View summary")).toBeInTheDocument();
    expect(screen.getByText("Score: 78")).toBeInTheDocument();
  });

  it("shows empty state when there are no sessions", async () => {
    vi.mocked(api.listSessions).mockResolvedValue({
      sessions: [],
      stats: {
        total_sessions: 0,
        completed_sessions: 0,
        average_overall_score: null,
        best_score: null,
      },
    });
    renderDashboard();
    expect(await screen.findByText(/No interviews yet/i)).toBeInTheDocument();
  });

  it("shows an error state with retry when the API fails", async () => {
    vi.mocked(api.listSessions).mockRejectedValue(new Error("boom"));
    renderDashboard();
    expect(await screen.findByText(/Evaluation problem/i)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Retry/i })).toBeInTheDocument();
  });

  it("navigates to configure when starting a new interview", async () => {
    vi.mocked(api.listSessions).mockResolvedValue(sessionsPayload);
    render(
      <MemoryRouter initialEntries={["/"]}>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/configure" element={<div>configure-page-marker</div>} />
        </Routes>
      </MemoryRouter>
    );
    const button = await screen.findByRole("button", { name: /Start New Interview/i });
    await userEvent.click(button);
    expect(await screen.findByText("configure-page-marker")).toBeInTheDocument();
  });
});