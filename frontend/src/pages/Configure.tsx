import {
  Button,
  Card,
  CardContent,
  FormControl,
  FormHelperText,
  InputLabel,
  MenuItem,
  Select,
  Typography,
  ToggleButton,
  ToggleButtonGroup,
  Box,
} from "@mui/material";
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { apiErrorMessage, createInterview } from "../services/api";
import { ErrorState } from "../components/ErrorState";
import { storeInterviewQuestions } from "../utils/interviewStorage";
import { LEVEL_LABELS, ROLE_LABELS } from "../theme/theme";
import type { InterviewType, Level, QuestionCount, Role } from "../types";

export function Configure() {
  const navigate = useNavigate();
  const [role, setRole] = useState<Role>("react_developer");
  const [level, setLevel] = useState<Level>("intermediate");
  const [interviewType, setInterviewType] = useState<InterviewType>("mixed");
  const [count, setCount] = useState<QuestionCount>(5);
  const [starting, setStarting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const start = async () => {
    setStarting(true);
    setError(null);
    try {
      const { session_id, questions } = await createInterview({
        role,
        level,
        interview_type: interviewType,
        question_count: count,
      });
      storeInterviewQuestions(session_id, questions);
      navigate(`/interview/${session_id}`);
    } catch (e) {
      setError(apiErrorMessage(e));
      setStarting(false);
    }
  };

  return (
    <Card>
      <CardContent>
        <Typography variant="h5" gutterBottom>
          Configure your interview
        </Typography>

        <FormControl fullWidth sx={{ mb: 3 }} required>
          <InputLabel id="role-label">Job role</InputLabel>
          <Select
            labelId="role-label"
            label="Job role"
            value={role}
            onChange={(e) => setRole(e.target.value as Role)}
          >
            {Object.entries(ROLE_LABELS).map(([value, label]) => (
              <MenuItem key={value} value={value}>
                {label}
              </MenuItem>
            ))}
          </Select>
        </FormControl>

        <FormControl fullWidth sx={{ mb: 3 }} required>
          <InputLabel id="level-label">Experience level</InputLabel>
          <Select
            labelId="level-label"
            label="Experience level"
            value={level}
            onChange={(e) => setLevel(e.target.value as Level)}
          >
            {Object.entries(LEVEL_LABELS).map(([value, label]) => (
              <MenuItem key={value} value={value}>
                {label}
              </MenuItem>
            ))}
          </Select>
        </FormControl>

        <Typography variant="subtitle2" gutterBottom>
          Interview type
        </Typography>
        <ToggleButtonGroup
          exclusive
          value={interviewType}
          onChange={(_, v) => v && setInterviewType(v)}
          sx={{ mb: 3, display: "flex" }}
        >
          <ToggleButton value="technical">Technical</ToggleButton>
          <ToggleButton value="behavioural">Behavioural</ToggleButton>
          <ToggleButton value="mixed">Mixed</ToggleButton>
        </ToggleButtonGroup>

        <Typography variant="subtitle2" gutterBottom>
          Number of questions
        </Typography>
        <ToggleButtonGroup
          exclusive
          value={count}
          onChange={(_, v) => v && setCount(v)}
          sx={{ mb: 3, display: "flex" }}
        >
          {[5, 10, 15].map((n) => (
            <ToggleButton key={n} value={n}>
              {n}
            </ToggleButton>
          ))}
        </ToggleButtonGroup>

        {error && <ErrorState message={error} />}

        <Box sx={{ display: "flex", justifyContent: "flex-end" }}>
          <Button variant="contained" size="large" onClick={start} disabled={starting}>
            {starting ? "Starting…" : "Start interview"}
          </Button>
        </Box>
        <FormHelperText>
          Questions are drawn from the curated question bank for your selection.
        </FormHelperText>
      </CardContent>
    </Card>
  );
}