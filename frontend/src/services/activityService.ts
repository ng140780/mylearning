import {
  getJson,
  requestFormData,
  requestJson,
  updateApiCsrfToken,
} from "./apiClient";
import type {
  ActivitySubmission,
  AssessmentDetail,
  CurrentSession,
  LearningActivity,
  ProgressSummary,
  QuizActivity,
  QuizAttempt,
  UserSession,
} from "../types/activities";

export function getQuiz(slug: string) {
  return getJson<QuizActivity>(
    `/api/activities/quizzes/${encodeURIComponent(slug)}/`,
  );
}

export function getQuizAttempts(slug: string) {
  return getJson<QuizAttempt[]>(
    `/api/activities/quizzes/${encodeURIComponent(slug)}/attempts/`,
  );
}

export function startQuizAttempt(slug: string) {
  return requestJson<QuizAttempt>(
    `/api/activities/quizzes/${encodeURIComponent(slug)}/start_attempt/`,
    "POST",
    {},
  );
}

export function submitQuizAttempt(
  attemptId: number,
  answers: Array<{ question_id: number; response: unknown }>,
  timeSpentSeconds: number,
) {
  return requestJson<QuizAttempt>(
    `/api/activities/quiz-attempts/${attemptId}/submit/`,
    "POST",
    { answers, time_spent_seconds: timeSpentSeconds },
  );
}

export function getAssignment(slug: string) {
  return getJson<LearningActivity>(
    `/api/activities/assignments/${encodeURIComponent(slug)}/`,
  );
}

export function getAssessment(id: string) {
  return getJson<AssessmentDetail>(
    `/api/activities/assessments/${encodeURIComponent(id)}/`,
  );
}

export function getSubmissions(slug: string) {
  return getJson<ActivitySubmission[]>(
    `/api/activities/assignments/${encodeURIComponent(slug)}/submissions/`,
  );
}

export function saveSubmission(
  slug: string,
  values: {
    status: "draft" | "submitted";
    submission_text: string;
    repository_url: string;
    files: File[];
    time_spent_seconds: number;
  },
) {
  const data = new FormData();
  data.set("status", values.status);
  data.set("submission_text", values.submission_text);
  data.set("repository_url", values.repository_url);
  data.set("time_spent_seconds", String(values.time_spent_seconds));
  values.files.forEach((file) => data.append("files", file));
  return requestFormData<ActivitySubmission>(
    `/api/activities/assignments/${encodeURIComponent(slug)}/submissions/`,
    data,
  );
}

export function getProgressSummary() {
  return getJson<ProgressSummary>("/api/progress/summary/");
}

export function getCurrentUser() {
  return getJson<CurrentSession>("/api/auth/me/");
}

export function getCsrfToken() {
  return getJson<{ csrfToken: string }>("/api/auth/csrf/").then((response) => {
    updateApiCsrfToken(response.csrfToken);
    return response.csrfToken;
  });
}

export async function login(username: string, password: string) {
  await getCsrfToken();
  const response = await requestJson<
    UserSession & { authenticated: true; csrfToken: string }
  >("/api/auth/login/", "POST", {
    username,
    password,
  });
  const { csrfToken, ...session } = response;
  updateApiCsrfToken(csrfToken);
  return session;
}

export async function logout() {
  await requestJson<void>("/api/auth/logout/", "POST", {});
  updateApiCsrfToken(null);
}

export function setLessonProgress(
  lessonId: number,
  action: "start" | "complete" | "time",
  seconds?: number,
) {
  return requestJson(`/api/progress/lessons/${lessonId}/`, "POST", {
    action,
    ...(seconds === undefined ? {} : { seconds }),
  });
}
