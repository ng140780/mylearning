import { Navigate, Route, Routes } from "react-router-dom";
import { AppLayout } from "./layouts/AppLayout";
import { NotFoundPage } from "./pages/NotFoundPage";
import { CourseCataloguePage } from "./pages/CourseCataloguePage";
import { CourseOverviewPage } from "./pages/CourseOverviewPage";
import { LessonPlayerPage } from "./pages/LessonPlayerPage";
import { PathwaysPage } from "./pages/PathwaysPage";
import { PathwayDetailPage } from "./pages/PathwayDetailPage";
import { ProgrammesPage } from "./pages/ProgrammesPage";
import { ProgrammeDetailPage } from "./pages/ProgrammeDetailPage";
import { ProgrammeEditorPage } from "./pages/ProgrammeEditorPage";
import { QuizPage } from "./pages/QuizPage";
import { AssignmentPage } from "./pages/AssignmentPage";
import { ProgressDashboardPage } from "./pages/ProgressDashboardPage";
import { LoginPage } from "./pages/LoginPage";
import { AssessmentResultsPage } from "./pages/AssessmentResultsPage";
import { SettingsPage } from "./pages/SettingsPage";
import { ResourcesPage } from "./pages/ResourcesPage";
import { MyLearningPage } from "./pages/MyLearningPage";

/** Keep routed domain pages inside the same responsive Stitch application shell. */
function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route element={<AppLayout />}>
        <Route path="/" element={<Navigate to="/dashboard" replace />} />
        <Route
          path="/dashboard"
          element={<ProgressDashboardPage title="Dashboard" />}
        />
        <Route path="/courses" element={<CourseCataloguePage />} />
        <Route path="/courses/:courseId" element={<CourseOverviewPage />} />
        <Route path="/learning" element={<MyLearningPage />} />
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
        <Route path="/quizzes/:quizId" element={<QuizPage />} />
        <Route path="/assignments/:assignmentId" element={<AssignmentPage />} />
        <Route
          path="/assessments/:assessmentId"
          element={<AssessmentResultsPage />}
        />
        <Route path="/resources" element={<ResourcesPage />} />
        <Route
          path="/analytics"
          element={<ProgressDashboardPage title="Progress & analytics" />}
        />
        <Route path="/settings" element={<SettingsPage />} />
        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes>
  );
}

export default App;
