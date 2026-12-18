import { Route, Routes } from "react-router-dom";
import { AppShell } from "./components/AppShell";
import { Configure } from "./pages/Configure";
import { Dashboard } from "./pages/Dashboard";
import { Interview } from "./pages/Interview";
import { Summary } from "./pages/Summary";

export function App() {
  return (
    <AppShell>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/configure" element={<Configure />} />
        <Route path="/interview/:sessionId" element={<Interview />} />
        <Route path="/sessions/:sessionId/summary" element={<Summary />} />
      </Routes>
    </AppShell>
  );
}