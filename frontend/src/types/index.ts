/** Shared types mirroring the backend Pydantic schemas. */

export type Role =
  | "react_developer"
  | "frontend_developer"
  | "javascript_developer"
  | "typescript_developer"
  | "full_stack_developer"
  | "nodejs_developer";

export type Level = "junior" | "intermediate" | "senior";
export type InterviewType = "technical" | "behavioural" | "mixed";
export type QuestionCount = 5 | 10 | 15;
export type Category = "technical" | "behavioural";

export interface Question {
  id: string;
  role: string;
  level: string;
  category: Category;
  difficulty: string;
  question: string;
  criteria: string[];
}

export interface StarScores {
  situation: number;
  task: number;
  action: number;
  result: number;
}

export interface TechnicalScores {
  correctness: number;
  conceptual_understanding: number;
  explanation_quality: number;
  practical_examples: number;
  completeness: number;
  best_practices: number;
}

interface EvaluationBase {
  overall_score: number;
  strengths: string[];
  improvements: string[];
  missing_points: string[];
  feedback: string;
  model_answer: string;
  recommended_duration_seconds: number;
}

export interface BehaviouralEvaluation extends EvaluationBase {
  category: "behavioural";
  star_scores: StarScores;
  communication_clarity: number;
  relevance: number;
}

export interface TechnicalEvaluation extends EvaluationBase {
  category: "technical";
  technical_scores: TechnicalScores;
}

export type Evaluation = BehaviouralEvaluation | TechnicalEvaluation;

export interface AnswerRecord {
  id: string;
  session_id: string;
  question_id: string;
  question_text: string;
  category: Category;
  answer_text: string;
  duration_seconds: number;
  evaluation: Evaluation | null;
  created_at: string;
}

export interface Session {
  id: string;
  role: string;
  level: string;
  interview_type: string;
  question_count: number;
  status: "in_progress" | "completed";
  overall_score: number | null;
  technical_avg: number | null;
  behavioural_avg: number | null;
  created_at: string;
  completed_at: string | null;
}

export interface SessionCreated {
  session_id: string;
  questions: Question[];
}

export interface SessionDetail {
  session: Session;
  answers: AnswerRecord[];
}

export interface StarAverages {
  situation: number;
  task: number;
  action: number;
  result: number;
}

export interface QuestionScore {
  question_id: string;
  question_text: string;
  category: Category;
  overall_score: number;
  duration_seconds: number;
}

export interface Summary {
  session_id: string;
  overall_score: number | null;
  technical_avg: number | null;
  behavioural_avg: number | null;
  star_averages: StarAverages | null;
  strongest_areas: string[];
  improvement_areas: string[];
  question_scores: QuestionScore[];
  recommended_topics: string[];
}

export interface DashboardStats {
  total_sessions: number;
  completed_sessions: number;
  average_overall_score: number | null;
  best_score: number | null;
}

export interface SessionsList {
  sessions: Session[];
  stats: DashboardStats;
}

export interface InterviewConfigPayload {
  role: Role;
  level: Level;
  interview_type: InterviewType;
  question_count: QuestionCount;
}

export interface AnswerSubmission {
  question_id: string;
  answer_text: string;
  duration_seconds: number;
}