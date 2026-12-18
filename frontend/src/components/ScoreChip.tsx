import { Chip } from "@mui/material";

interface ScoreChipProps {
  score: number | null | undefined;
  label?: string;
}

/** Colour-coded score chip: green ≥80, amber ≥60, red below. */
export function ScoreChip({ score, label }: ScoreChipProps) {
  if (score === null || score === undefined) {
    return <Chip label={label ? `${label}: —` : "—"} size="small" variant="outlined" />;
  }
  const color = score >= 80 ? "success" : score >= 60 ? "warning" : "error";
  const text = label ? `${label}: ${score}` : `${score}`;
  return <Chip label={text} size="small" color={color} />;
}