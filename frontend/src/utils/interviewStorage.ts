import type { Question } from "../types";

/**
 * Persists the question list for a session so the interview workspace can
 * survive page refreshes. The backend returns questions only at creation.
 */
export function storeInterviewQuestions(sessionId: string, questions: Question[]) {
  sessionStorage.setItem(`interview-questions-${sessionId}`, JSON.stringify(questions));
}

export function loadInterviewQuestions(sessionId: string): Question[] | null {
  const stored = sessionStorage.getItem(`interview-questions-${sessionId}`);
  if (!stored) return null;
  try {
    return JSON.parse(stored) as Question[];
  } catch {
    return null;
  }
}