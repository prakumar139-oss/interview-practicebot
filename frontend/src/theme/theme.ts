import { createTheme } from "@mui/material/styles";

export const theme = createTheme({
  palette: {
    mode: "light",
    primary: { main: "#1a56db" },
    secondary: { main: "#0e9f6e" },
    background: { default: "#f6f7f9", paper: "#ffffff" },
  },
  typography: {
    fontFamily: "'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif",
    h4: { fontWeight: 700 },
    h5: { fontWeight: 700 },
    h6: { fontWeight: 600 },
  },
  shape: { borderRadius: 10 },
  components: {
    MuiCard: {
      styleOverrides: {
        root: { boxShadow: "0 1px 3px rgba(16,24,40,0.08)" },
      },
    },
    MuiButton: {
      styleOverrides: { root: { textTransform: "none", fontWeight: 600 } },
    },
  },
});

export const ROLE_LABELS: Record<string, string> = {
  react_developer: "React Developer",
  frontend_developer: "Frontend Developer",
  javascript_developer: "JavaScript Developer",
  typescript_developer: "TypeScript Developer",
  full_stack_developer: "Full Stack Developer",
  nodejs_developer: "Node.js Developer",
};

export const LEVEL_LABELS: Record<string, string> = {
  junior: "Junior (0–2 years)",
  intermediate: "Intermediate (3–5 years)",
  senior: "Senior (6–10 years)",
};