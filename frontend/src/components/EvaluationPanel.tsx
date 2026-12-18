import {
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  Divider,
  Grid,
  LinearProgress,
  List,
  ListItem,
  ListItemText,
  Paper,
  Typography,
} from "@mui/material";
import type { Evaluation } from "../types";
import { ScoreChip } from "./ScoreChip";

interface EvaluationPanelProps {
  evaluation: Evaluation;
  answerText: string;
  onNext: () => void;
  isLast: boolean;
}

function ScoreBar({ label, score }: { label: string; score: number }) {
  return (
    <Box sx={{ mb: 1.5 }}>
      <Box sx={{ display: "flex", justifyContent: "space-between" }}>
        <Typography variant="body2">{label}</Typography>
        <Typography variant="body2" sx={{ fontWeight: 600 }}>
          {score}
        </Typography>
      </Box>
      <LinearProgress
        variant="determinate"
        value={score}
        color={score >= 80 ? "success" : score >= 60 ? "warning" : "error"}
      />
    </Box>
  );
}

function BulletList({ title, items, color }: { title: string; items: string[]; color: string }) {
  if (!items.length) return null;
  return (
    <Box sx={{ mb: 2 }}>
      <Typography variant="subtitle2" color={color} gutterBottom>
        {title}
      </Typography>
      <List dense>
        {items.map((item, i) => (
          <ListItem key={i} disableGutters>
            <ListItemText
              slotProps={{ primary: { variant: "body2" } }}
              primary={item}
            />
          </ListItem>
        ))}
      </List>
    </Box>
  );
}

export function EvaluationPanel({ evaluation, answerText, onNext, isLast }: EvaluationPanelProps) {
  const isBehavioural = evaluation.category === "behavioural";

  return (
    <Card variant="outlined" sx={{ mt: 3 }}>
      <CardContent>
        <Box sx={{ display: "flex", alignItems: "center", gap: 2, mb: 2, flexWrap: "wrap" }}>
          <Typography variant="h6">Evaluation</Typography>
          <ScoreChip score={evaluation.overall_score} label="Overall" />
          <Chip
            label={isBehavioural ? "Behavioural (STAR)" : "Technical"}
            size="small"
            variant="outlined"
          />
          <Chip
            label={`Recommended duration: ${evaluation.recommended_duration_seconds}s`}
            size="small"
            variant="outlined"
          />
        </Box>

        <Typography variant="subtitle2" gutterBottom>
          Your answer
        </Typography>
        <Paper variant="outlined" sx={{ p: 2, mb: 2, whiteSpace: "pre-wrap", maxHeight: 200, overflow: "auto" }}>
          <Typography variant="body2">{answerText}</Typography>
        </Paper>

        <Typography variant="subtitle2" gutterBottom>
          Score breakdown
        </Typography>
        <Grid container spacing={3} sx={{ mb: 2 }}>
          <Grid size={{ xs: 12, md: 6 }}>
            {isBehavioural ? (
              <>
                <ScoreBar label="Situation" score={evaluation.star_scores.situation} />
                <ScoreBar label="Task" score={evaluation.star_scores.task} />
                <ScoreBar label="Action" score={evaluation.star_scores.action} />
                <ScoreBar label="Result" score={evaluation.star_scores.result} />
                <ScoreBar label="Communication clarity" score={evaluation.communication_clarity} />
                <ScoreBar label="Relevance" score={evaluation.relevance} />
              </>
            ) : (
              <>
                <ScoreBar label="Correctness" score={evaluation.technical_scores.correctness} />
                <ScoreBar label="Conceptual understanding" score={evaluation.technical_scores.conceptual_understanding} />
                <ScoreBar label="Explanation quality" score={evaluation.technical_scores.explanation_quality} />
                <ScoreBar label="Practical examples" score={evaluation.technical_scores.practical_examples} />
                <ScoreBar label="Completeness" score={evaluation.technical_scores.completeness} />
                <ScoreBar label="Best practices" score={evaluation.technical_scores.best_practices} />
              </>
            )}
          </Grid>
          <Grid size={{ xs: 12, md: 6 }}>
            <BulletList title="Strengths" items={evaluation.strengths} color="success.main" />
            <BulletList title="Improvements" items={evaluation.improvements} color="warning.main" />
            <BulletList title="Missing points" items={evaluation.missing_points} color="error.main" />
          </Grid>
        </Grid>

        <Divider sx={{ my: 2 }} />

        <Typography variant="subtitle2" gutterBottom>
          Feedback
        </Typography>
        <Typography variant="body2" sx={{ mb: 2 }}>
          {evaluation.feedback}
        </Typography>

        <Typography variant="subtitle2" gutterBottom>
          Model answer (example — not your achievement)
        </Typography>
        <Paper variant="outlined" sx={{ p: 2, mb: 2, whiteSpace: "pre-wrap", bgcolor: "grey.50" }}>
          <Typography variant="body2">{evaluation.model_answer}</Typography>
        </Paper>

        <Button variant="contained" onClick={onNext} fullWidth>
          {isLast ? "Finish interview" : "Next question"}
        </Button>
      </CardContent>
    </Card>
  );
}