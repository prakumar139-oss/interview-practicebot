/** Axios API client for the Interview Practice Bot backend. */

import axios from "axios";
import type {
  AnswerRecord,
  AnswerSubmission,
  InterviewConfigPayload,
  SessionCreated,
  SessionDetail,
  SessionsList,
  Summary,
} from "../types";

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api",
  timeout: 120000,
});

export async function createInterview(
  config: InterviewConfigPayload
): Promise<SessionCreated> {
  const { data } = await api.post<SessionCreated>("/interviews", config);
  return data;
}

export async function getSession(sessionId: string): Promise<SessionDetail> {
  const { data } = await api.get<SessionDetail>(`/interviews/${sessionId}`);
  return data;
}

export async function submitAnswer(
  sessionId: string,
  submission: AnswerSubmission
): Promise<AnswerRecord> {
  const { data } = await api.post<{ answer: AnswerRecord }>(
    `/interviews/${sessionId}/answers`,
    submission
  );
  return data.answer;
}

export async function completeInterview(sessionId: string) {
  const { data } = await api.post(`/interviews/${sessionId}/complete`);
  return data;
}

export async function getSummary(sessionId: string): Promise<Summary> {
  const { data } = await api.get<Summary>(`/interviews/${sessionId}/summary`);
  return data;
}

export async function listSessions(): Promise<SessionsList> {
  const { data } = await api.get<SessionsList>("/sessions");
  return data;
}

/** Extract a user-friendly message from an API error. */
export function apiErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const detail = (error.response?.data as { detail?: string } | undefined)?.detail;
    if (detail) return detail;
    if (error.code === "ECONNABORTED") return "The request timed out. Please try again.";
    return "Could not reach the server. Is the backend running?";
  }
  return error instanceof Error ? error.message : "Unexpected error";
}