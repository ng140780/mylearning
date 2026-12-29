import { Navigate, Route, Routes } from "react-router-dom";
import { AppLayout } from "./layouts/AppLayout";
import { FoundationPage } from "./pages/FoundationPage";
import { NotFoundPage } from "./pages/NotFoundPage";

/**
 * Route configuration is deliberately small in Phase 1.
 * It establishes navigation ownership without inventing course, pathway,
 * programme, or learner functionality that belongs to later phases.
 */
function App() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route path="/" element={<Navigate to="/dashboard" replace />} />
        <Route path="/dashboard" element={<FoundationPage />} />
        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes>
  );
}

export default App;
