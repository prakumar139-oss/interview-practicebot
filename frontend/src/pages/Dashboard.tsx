import {
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  Grid,
  Paper,
  Typography,
} from "@mui/material";
import { useNavigate } from "react-router-dom";
import { useEffect, useState } from "react";
import { apiErrorMessage, listSessions } from "../services/api";
import { ErrorState } from "../components/ErrorState";
import { LoadingState } from "../components/LoadingState";
import { ScoreChip } from "../components/ScoreChip";
import { LEVEL_LABELS, ROLE_LABELS } from "../theme/theme";
import type { SessionsList } from "../types";

export function Dashboard() {
  const navigate = useNavigate();
  const [data, setData] = useState<SessionsList | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = () => {
    setError(null);
    listSessions()
      .then(setData)
      .catch((e) => setError(apiErrorMessage(e)));
  };

  useEffect(load, []);

  const roles = Object.entries(ROLE_LABELS);

  return (
    <Box>
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Typography variant="h4" gutterBottom>
            Welcome to Interview Practice Bot
          </Typography>
          <Typography color="text.secondary" sx={{ mb: 2 }}>
            Practise technical and behavioural interviews with AI feedback, STAR
            evaluation, and model answers.
          </Typography>
          <Button variant="contained" size="large" onClick={() => navigate("/configure")}>
            Start New Interview
          </Button>
        </CardContent>
      </Card>

      <Typography variant="h6" gutterBottom>
        Available interview roles
      </Typography>
      <Grid container spacing={1.5} sx={{ mb: 4 }}>
        {roles.map(([value, label]) => (
          <Grid size={{ xs: 6, sm: 4 }} key={value}>
            <Paper variant="outlined" sx={{ p: 1.5, textAlign: "center" }}>
              <Typography variant="body2" sx={{ fontWeight: 600 }}>
                {label}
              </Typography>
            </Paper>
          </Grid>
        ))}
      </Grid>

      <Typography variant="h6" gutterBottom>
        Overall performance
      </Typography>
      {error ? (
        <ErrorState message={error} onRetry={load} />
      ) : !data ? (
        <LoadingState message="Loading your sessions…" />
      ) : (
        <>
          <Grid container spacing={2} sx={{ mb: 3 }}>
            <Grid size={{ xs: 6, sm: 3 }}>
              <Paper variant="outlined" sx={{ p: 2, textAlign: "center" }}>
                <Typography variant="h5">{data.stats.total_sessions}</Typography>
                <Typography variant="caption" color="text.secondary">
                  Sessions
                </Typography>
              </Paper>
            </Grid>
            <Grid size={{ xs: 6, sm: 3 }}>
              <Paper variant="outlined" sx={{ p: 2, textAlign: "center" }}>
                <Typography variant="h5">{data.stats.completed_sessions}</Typography>
                <Typography variant="caption" color="text.secondary">
                  Completed
                </Typography>
              </Paper>
            </Grid>
            <Grid size={{ xs: 6, sm: 3 }}>
              <Paper variant="outlined" sx={{ p: 2, textAlign: "center" }}>
                <Typography variant="h5">
                  {data.stats.average_overall_score ?? "—"}
                </Typography>
                <Typography variant="caption" color="text.secondary">
                  Average score
                </Typography>
              </Paper>
            </Grid>
            <Grid size={{ xs: 6, sm: 3 }}>
              <Paper variant="outlined" sx={{ p: 2, textAlign: "center" }}>
                <Typography variant="h5">{data.stats.best_score ?? "—"}</Typography>
                <Typography variant="caption" color="text.secondary">
                  Best score
                </Typography>
              </Paper>
            </Grid>
          </Grid>

          <Typography variant="h6" gutterBottom>
            Previous sessions
          </Typography>
          {data.sessions.length === 0 ? (
            <Paper variant="outlined" sx={{ p: 4, textAlign: "center" }}>
              <Typography color="text.secondary">
                No interviews yet. Start your first one above.
              </Typography>
            </Paper>
          ) : (
            data.sessions.map((session) => (
              <Paper key={session.id} variant="outlined" sx={{ p: 2, mb: 1.5 }}>
                <Box
                  sx={{
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "center",
                    flexWrap: "wrap",
                    gap: 1,
                  }}
                >
                  <Box>
                    <Typography sx={{ fontWeight: 600 }}>
                      {ROLE_LABELS[session.role] ?? session.role} ·{" "}
                      {LEVEL_LABELS[session.level] ?? session.level}
                    </Typography>
                    <Typography variant="caption" color="text.secondary">
                      {new Date(session.created_at).toLocaleString()} ·{" "}
                      {session.interview_type} · {session.question_count} questions
                    </Typography>
                  </Box>
                  <Box sx={{ display: "flex", gap: 1, alignItems: "center" }}>
                    <Chip
                      label={session.status === "completed" ? "Completed" : "In progress"}
                      size="small"
                      color={session.status === "completed" ? "success" : "info"}
                      variant="outlined"
                    />
                    <ScoreChip score={session.overall_score} label="Score" />
                    <Button
                      size="small"
                      onClick={() =>
                        navigate(
                          session.status === "completed"
                            ? `/sessions/${session.id}/summary`
                            : `/interview/${session.id}`
                        )
                      }
                    >
                      {session.status === "completed" ? "View summary" : "Continue"}
                    </Button>
                  </Box>
                </Box>
              </Paper>
            ))
          )}
        </>
      )}
    </Box>
  );
}