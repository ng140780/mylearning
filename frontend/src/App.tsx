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
import { LoginPage } from "./pages/LoginPage";
import { AssessmentResultsPage } from "./pages/AssessmentResultsPage";
import { SettingsPage } from "./pages/SettingsPage";
import { ResourcesPage } from "./pages/ResourcesPage";
import { MyLearningPage } from "./pages/MyLearningPage";
import { PersonalDashboardPage } from "./pages/PersonalDashboardPage";
import { NotesPage } from "./pages/NotesPage";
import { PlannerPage } from "./pages/PlannerPage";
import { GlobalSearchPage } from "./pages/GlobalSearchPage";
import { LearnerAnalyticsPage } from "./pages/LearnerAnalyticsPage";
import { AdminDashboardPage } from "./pages/AdminDashboardPage";
import { AdminCoursesPage } from "./pages/AdminCoursesPage";
import { AdminCourseEditorPage } from "./pages/AdminCourseEditorPage";
import { AdminActivitiesPage } from "./pages/AdminActivitiesPage";
import { AdminAIPage } from "./pages/AdminAIPage";
import { AIAssistantPage } from "./pages/AIAssistantPage";

/** Keep routed domain pages inside the same responsive Stitch application shell. */
function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route element={<AppLayout />}>
        <Route path="/" element={<Navigate to="/dashboard" replace />} />
        <Route
          path="/dashboard"
          element={<PersonalDashboardPage />}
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
        <Route path="/notes" element={<NotesPage />} />
        <Route path="/planner" element={<PlannerPage />} />
        <Route path="/search" element={<GlobalSearchPage />} />
        <Route
          path="/analytics"
          element={<LearnerAnalyticsPage />}
        />
        <Route path="/settings" element={<SettingsPage />} />
        <Route path="/admin" element={<AdminDashboardPage />} />
        <Route path="/admin/courses" element={<AdminCoursesPage />} />
        <Route
          path="/admin/courses/:courseSlug"
          element={<AdminCourseEditorPage />}
        />
        <Route path="/admin/activities" element={<AdminActivitiesPage />} />
        <Route path="/admin/ai" element={<AdminAIPage />} />
        <Route path="/assistant" element={<AIAssistantPage />} />
        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes>
  );
}

export default App;
