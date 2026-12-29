import { Navigate, Route, Routes } from "react-router-dom";
import { AppLayout } from "./layouts/AppLayout";
import { NotFoundPage } from "./pages/NotFoundPage";
import { ScreenPlaceholderPage } from "./pages/ScreenPlaceholderPage";
import { CourseCataloguePage } from "./pages/CourseCataloguePage";
import { CourseOverviewPage } from "./pages/CourseOverviewPage";
import { LessonPlayerPage } from "./pages/LessonPlayerPage";
import { PathwaysPage } from "./pages/PathwaysPage";
import { PathwayDetailPage } from "./pages/PathwayDetailPage";
import { ProgrammesPage } from "./pages/ProgrammesPage";
import { ProgrammeDetailPage } from "./pages/ProgrammeDetailPage";
import { ProgrammeEditorPage } from "./pages/ProgrammeEditorPage";

/** Keep routed domain pages inside the same responsive Stitch application shell. */
function App() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route path="/" element={<Navigate to="/dashboard" replace />} />
        <Route path="/dashboard" element={<ScreenPlaceholderPage />} />
        <Route path="/courses" element={<CourseCataloguePage />} />
        <Route path="/courses/:courseId" element={<CourseOverviewPage />} />
        <Route path="/learning" element={<ScreenPlaceholderPage />} />
        <Route path="/lessons/:lessonId" element={<LessonPlayerPage />} />
        <Route path="/pathways" element={<PathwaysPage />} />
        <Route path="/pathways/:pathwayId" element={<PathwayDetailPage />} />
        <Route path="/programmes" element={<ProgrammesPage />} />
        <Route
          path="/programmes/:programmeId"
          element={<ProgrammeDetailPage />}
        />
        <Route
          path="/programmes/:programmeId/editor"
          element={<ProgrammeEditorPage />}
        />
        <Route path="/quizzes/:quizId" element={<ScreenPlaceholderPage />} />
        <Route
          path="/assignments/:assignmentId"
          element={<ScreenPlaceholderPage />}
        />
        <Route path="/resources" element={<ScreenPlaceholderPage />} />
        <Route path="/analytics" element={<ScreenPlaceholderPage />} />
        <Route path="/settings" element={<ScreenPlaceholderPage />} />
        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes>
  );
}

export default App;
