import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  LinearProgress,
  TextField,
  Typography,
} from "@mui/material";
import { useCallback, useEffect, useMemo, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { apiErrorMessage, completeInterview, getSession, submitAnswer } from "../services/api";
import { ErrorState } from "../components/ErrorState";
import { EvaluationPanel } from "../components/EvaluationPanel";
import { LoadingState } from "../components/LoadingState";
import { formatDuration, useAnswerTimer } from "../hooks/useAnswerTimer";
import { loadInterviewQuestions } from "../utils/interviewStorage";
import type { AnswerRecord, Question, SessionDetail } from "../types";

export function Interview() {
  const { sessionId } = useParams<{ sessionId: string }>();
  const navigate = useNavigate();

  const [detail, setDetail] = useState<SessionDetail | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [index] = useState(0);
  const [answer, setAnswer] = useState("");
  const [evaluating, setEvaluating] = useState(false);
  const [evalError, setEvalError] = useState<string | null>(null);
  const [currentEvaluation, setCurrentEvaluation] = useState<AnswerRecord | null>(null);
  const [completing, setCompleting] = useState(false);

  const timerRunning = !currentEvaluation && !evaluating;
  const { elapsedSeconds, suggestion, reset } = useAnswerTimer(timerRunning);

  const load = useCallback(() => {
    if (!sessionId) return;
    setLoadError(null);
    getSession(sessionId)
      .then(setDetail)
      .catch((e) => setLoadError(apiErrorMessage(e)));
  }, [sessionId]);

  useEffect(load, [load]);

  const [activeQuestions, setActiveQuestions] = useState<Question[]>([]);

  // On first load, restore the question list persisted at creation time
  // (the backend returns questions only at creation).
  useEffect(() => {
    if (!sessionId || !detail) return;
    const stored = loadInterviewQuestions(sessionId);
    if (stored) {
      setActiveQuestions(stored);
      return;
    }
    if (detail.answers.length === 0 && detail.session.status === "in_progress") {
      setLoadError(
        "Question list not found for this session. Please start a new interview from the dashboard."
      );
    }
  }, [sessionId, detail]);

  const answeredIds = useMemo(
    () => new Set(detail?.answers.map((a) => a.question_id) ?? []),
    [detail]
  );

  const remaining = activeQuestions.filter((q) => !answeredIds.has(q.id));
  const currentQuestion = remaining[index] ?? null;
  const answeredCount = detail?.answers.length ?? 0;
  const total = activeQuestions.length || detail?.session.question_count || 0;
  const isLast = answeredCount + 1 >= total;

  const submit = async () => {
    if (!sessionId || !currentQuestion || !answer.trim()) return;
    setEvaluating(true);
    setEvalError(null);
    try {
      const record = await submitAnswer(sessionId, {
        question_id: currentQuestion.id,
        answer_text: answer.trim(),
        duration_seconds: elapsedSeconds,
      });
      setCurrentEvaluation(record);
    } catch (e) {
      // Preserve the answer text so the candidate does not lose it.
      setEvalError(apiErrorMessage(e));
    } finally {
      setEvaluating(false);
    }
  };

  const next = async () => {
    setAnswer("");
    setCurrentEvaluation(null);
    setEvalError(null);
    reset();
    if (isLast && sessionId) {
      setCompleting(true);
      try {
        await completeInterview(sessionId);
        navigate(`/sessions/${sessionId}/summary`);
      } catch (e) {
        setEvalError(apiErrorMessage(e));
        setCompleting(false);
      }
    }
  };

  if (loadError) {
    return (
      <Box>
        <ErrorState message={loadError} onRetry={load} />
        <Button onClick={() => navigate("/")}>Back to dashboard</Button>
      </Box>
    );
  }

  if (!detail || (!activeQuestions.length && !detail.answers.length)) {
    return <LoadingState message="Loading interview…" />;
  }

  if (!currentQuestion && !currentEvaluation) {
    return <LoadingState message="Preparing…" />;
  }

  return (
    <Box>
      <Box sx={{ mb: 2 }}>
        <Box sx={{ display: "flex", justifyContent: "space-between", mb: 1 }}>
          <Typography variant="body2" color="text.secondary">
            Question {Math.min(answeredCount + 1, total)} of {total} ·{" "}
            {remaining.length - (currentEvaluation ? 1 : 0)} remaining after this
          </Typography>
          <Chip
            label={`⏱ ${formatDuration(elapsedSeconds)}`}
            size="small"
            variant="outlined"
            aria-label="Answer timer"
          />
        </Box>
        <LinearProgress variant="determinate" value={total ? (answeredCount / total) * 100 : 0} />
      </Box>

      {suggestion && (
        <Alert severity="info" sx={{ mb: 2 }} role="status">
          {suggestion}
        </Alert>
      )}

      {currentEvaluation ? (
        <EvaluationPanel
          evaluation={currentEvaluation.evaluation!}
          answerText={currentEvaluation.answer_text}
          onNext={next}
          isLast={isLast}
        />
      ) : (
        currentQuestion && (
          <Card>
            <CardContent>
              <Box sx={{ display: "flex", gap: 1, mb: 2 }}>
                <Chip
                  label={currentQuestion.category === "behavioural" ? "Behavioural" : "Technical"}
                  size="small"
                  color={currentQuestion.category === "behavioural" ? "secondary" : "primary"}
                />
                <Chip label={currentQuestion.difficulty} size="small" variant="outlined" />
              </Box>
              <Typography variant="h6" sx={{ mb: 2 }}>
                {currentQuestion.question}
              </Typography>
              <TextField
                multiline
                minRows={8}
                fullWidth
                placeholder="Type your answer here…"
                value={answer}
                onChange={(e) => setAnswer(e.target.value)}
                disabled={evaluating}
                aria-label="Your answer"
              />
              {evalError && (
                <Box sx={{ mt: 2 }}>
                  <ErrorState message={evalError} />
                  <Typography variant="caption" color="text.secondary">
                    Your answer has been preserved — you can retry submitting it.
                  </Typography>
                </Box>
              )}
              <Button
                variant="contained"
                sx={{ mt: 2 }}
                onClick={submit}
                disabled={evaluating || !answer.trim()}
                fullWidth
                size="large"
              >
                {evaluating ? "Evaluating your answer…" : "Submit answer"}
              </Button>
            </CardContent>
          </Card>
        )
      )}
      {completing && <LoadingState message="Finishing your interview…" />}
    </Box>
  );
}

