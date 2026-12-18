import {
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  Divider,
  Grid,
  List,
  ListItem,
  ListItemText,
  Paper,
  Typography,
} from "@mui/material";
import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { apiErrorMessage, getSummary } from "../services/api";
import { ErrorState } from "../components/ErrorState";
import { LoadingState } from "../components/LoadingState";
import { ScoreChip } from "../components/ScoreChip";
import { formatDuration } from "../hooks/useAnswerTimer";
import type { Summary as SummaryType } from "../types";

export function Summary() {
  const { sessionId } = useParams<{ sessionId: string }>();
  const navigate = useNavigate();
  const [summary, setSummary] = useState<SummaryType | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = () => {
    if (!sessionId) return;
    setError(null);
    getSummary(sessionId)
      .then(setSummary)
      .catch((e) => setError(apiErrorMessage(e)));
  };

  useEffect(load, [sessionId]);

  if (error) return <ErrorState message={error} onRetry={load} />;
  if (!summary) return <LoadingState message="Building your summary…" />;

  return (
    <Box>
      <Typography variant="h5" gutterBottom>
        Interview summary
      </Typography>

      <Grid container spacing={2} sx={{ mb: 3 }}>
        <Grid size={{ xs: 6, sm: 3 }}>
          <Paper variant="outlined" sx={{ p: 2, textAlign: "center" }}>
            <Typography variant="h4">{summary.overall_score ?? "—"}</Typography>
            <Typography variant="caption" color="text.secondary">
              Overall score
            </Typography>
          </Paper>
        </Grid>
        <Grid size={{ xs: 6, sm: 3 }}>
          <Paper variant="outlined" sx={{ p: 2, textAlign: "center" }}>
            <Typography variant="h4">{summary.technical_avg ?? "—"}</Typography>
            <Typography variant="caption" color="text.secondary">
              Technical average
            </Typography>
          </Paper>
        </Grid>
        <Grid size={{ xs: 6, sm: 3 }}>
          <Paper variant="outlined" sx={{ p: 2, textAlign: "center" }}>
            <Typography variant="h4">{summary.behavioural_avg ?? "—"}</Typography>
            <Typography variant="caption" color="text.secondary">
              Behavioural average
            </Typography>
          </Paper>
        </Grid>
        <Grid size={{ xs: 6, sm: 3 }}>
          <Paper variant="outlined" sx={{ p: 2, textAlign: "center" }}>
            {summary.star_averages ? (
              <>
                <Typography variant="body2">
                  S {summary.star_averages.situation} · T {summary.star_averages.task} · A{" "}
                  {summary.star_averages.action} · R {summary.star_averages.result}
                </Typography>
                <Typography variant="caption" color="text.secondary">
                  STAR averages
                </Typography>
              </>
            ) : (
              <Typography variant="body2" color="text.secondary">
                No behavioural answers
              </Typography>
            )}
          </Paper>
        </Grid>
      </Grid>

      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Grid container spacing={3}>
            <Grid size={{ xs: 12, md: 6 }}>
              <Typography variant="subtitle1" color="success.main" gutterBottom>
                Strongest areas
              </Typography>
              {summary.strongest_areas.length ? (
                <List dense>
                  {summary.strongest_areas.map((s, i) => (
                    <ListItem key={i} disableGutters>
                      <ListItemText slotProps={{ primary: { variant: "body2" } }} primary={s} />
                    </ListItem>
                  ))}
                </List>
              ) : (
                <Typography variant="body2" color="text.secondary">
                  Not enough evaluated answers yet.
                </Typography>
              )}
            </Grid>
            <Grid size={{ xs: 12, md: 6 }}>
              <Typography variant="subtitle1" color="warning.main" gutterBottom>
                Areas to improve
              </Typography>
              {summary.improvement_areas.length ? (
                <List dense>
                  {summary.improvement_areas.map((s, i) => (
                    <ListItem key={i} disableGutters>
                      <ListItemText slotProps={{ primary: { variant: "body2" } }} primary={s} />
                    </ListItem>
                  ))}
                </List>
              ) : (
                <Typography variant="body2" color="text.secondary">
                  Nothing flagged — nice work.
                </Typography>
              )}
            </Grid>
          </Grid>
        </CardContent>
      </Card>

      <Typography variant="h6" gutterBottom>
        Question-wise scores
      </Typography>
      {summary.question_scores.map((q, i) => (
        <Paper key={i} variant="outlined" sx={{ p: 2, mb: 1.5 }}>
          <Box sx={{ display: "flex", justifyContent: "space-between", gap: 1, flexWrap: "wrap" }}>
            <Box sx={{ flex: 1, minWidth: 200 }}>
              <Typography variant="body2" sx={{ fontWeight: 600 }}>
                {q.question_text}
              </Typography>
              <Typography variant="caption" color="text.secondary">
                {q.category} · answered in {formatDuration(q.duration_seconds)}
              </Typography>
            </Box>
            <ScoreChip score={q.overall_score} />
          </Box>
        </Paper>
      ))}

      <Typography variant="h6" gutterBottom sx={{ mt: 3 }}>
        Recommended topics to practise
      </Typography>
      <Paper variant="outlined" sx={{ p: 2, mb: 3 }}>
        {summary.recommended_topics.length ? (
          <List dense>
            {summary.recommended_topics.map((t, i) => (
              <ListItem key={i} disableGutters>
                <ListItemText slotProps={{ primary: { variant: "body2" } }} primary={t} />
              </ListItem>
            ))}
          </List>
        ) : (
          <Typography variant="body2" color="text.secondary">
            No specific recommendations.
          </Typography>
        )}
      </Paper>

      <Divider sx={{ mb: 3 }} />
      <Button variant="contained" onClick={() => navigate("/")}>
        Back to dashboard
      </Button>
      <Chip label={`Session ${sessionId?.slice(0, 8)}…`} sx={{ ml: 2 }} variant="outlined" size="small" />
    </Box>
  );
}