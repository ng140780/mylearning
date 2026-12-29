import { Navigate, Route, Routes } from "react-router-dom";
import { AppLayout } from "./layouts/AppLayout";
import { NotFoundPage } from "./pages/NotFoundPage";
import { ScreenPlaceholderPage } from "./pages/ScreenPlaceholderPage";
import { CourseCataloguePage } from "./pages/CourseCataloguePage";
import { CourseOverviewPage } from "./pages/CourseOverviewPage";
import { LessonPlayerPage } from "./pages/LessonPlayerPage";

/**
 * Phase 2 establishes every Stitch route while leaving domain behaviour for
 * later phases. Route parameters are retained so detail and editor pages can
 * later replace placeholder content without changing navigation ownership.
 */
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
        <Route path="/pathways" element={<ScreenPlaceholderPage />} />
        <Route
          path="/pathways/:pathwayId"
          element={<ScreenPlaceholderPage />}
        />
        <Route path="/programmes" element={<ScreenPlaceholderPage />} />
        <Route
          path="/programmes/:programmeId"
          element={<ScreenPlaceholderPage />}
        />
        <Route
          path="/programmes/:programmeId/editor"
          element={<ScreenPlaceholderPage />}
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
