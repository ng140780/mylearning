import { getJson, requestJson } from "./apiClient";

export interface PersonalDashboard {
  courses: Array<{ id: number; title: string; status: string; completion_percent: string | number; href: string | null }>;
  pathways: Array<{ id: number; title: string; status: string; completion_percent: string | number; href: string | null }>;
  programmes: Array<{ id: number; title: string; status: string; completion_percent: string | number; href: string | null }>;
  upcoming: Array<{ id: number; title: string; target_date: string; status: string; overdue: boolean }>;
  overdue_count: number;
  unfinished_activities: Array<{ id: number; title: string; activity_type: string; due_at: string | null; slug: string }>;
  recent_activity: Array<{ id: number; title: string; status: string; completion_percent: string | number; updated_at: string }>;
}

export interface LearnerAnalytics {
  time: { time_spent_seconds: number; data_available: boolean };
  completion: Record<string, number>;
  quiz_performance: { attempts: number; average_score: number | null; average_maximum_marks: number | null; passed: number; data_available: boolean };
  assignment_results: { submissions: number; graded: number; data_available: boolean };
  consistency: { active_days_30: number; recent_updates: number; data_available: boolean };
  progress_over_time: Array<{ date: string; updates: number }>;
  recent_activity: Array<{ id: number; status: string; completion_percent: string | number; updated_at: string }>;
}

export interface LessonNote {
  id: number;
  lesson: number;
  lesson_title: string;
  lesson_slug: string;
  title: string;
  body: string;
  created_at: string;
  updated_at: string;
}

export interface ScheduleItem {
  id: number;
  title: string;
  notes: string;
  target_date: string;
  planned_minutes: number;
  actual_minutes: number;
  status: "planned" | "in_progress" | "completed" | "cancelled";
  created_at: string;
  updated_at: string;
}

export interface SearchResult {
  type: string;
  title: string;
  description: string;
  href: string;
}

export function getPersonalDashboard() {
  return getJson<PersonalDashboard>("/api/personal/dashboard/");
}

export function getLearnerAnalytics() {
  return getJson<LearnerAnalytics>("/api/personal/analytics/");
}

export function getNotes(search = "") {
  return getJson<{ count: number; results: LessonNote[] }>("/api/personal/notes/", { search });
}

export function createNote(values: { lesson: number; title: string; body: string }) {
  return requestJson<LessonNote>("/api/personal/notes/", "POST", values);
}

export function updateNote(id: number, values: { title?: string; body?: string }) {
  return requestJson<LessonNote>(`/api/personal/notes/${id}/`, "PATCH", values);
}

export function deleteNote(id: number) {
  return requestJson<void>(`/api/personal/notes/${id}/`, "DELETE");
}

export function getSchedule(overdue = false) {
  return getJson<{ count: number; results: ScheduleItem[] }>("/api/personal/schedule/", {
    overdue: overdue ? "true" : undefined,
  });
}

export function createScheduleItem(values: {
  title: string;
  notes: string;
  target_date: string;
  planned_minutes: number;
  status: ScheduleItem["status"];
}) {
  return requestJson<ScheduleItem>("/api/personal/schedule/", "POST", values);
}

export function updateScheduleItem(
  id: number,
  values: Partial<{
    title: string;
    notes: string;
    target_date: string;
    planned_minutes: number;
    actual_minutes: number;
    status: ScheduleItem["status"];
  }>,
) {
  return requestJson<ScheduleItem>(`/api/personal/schedule/${id}/`, "PATCH", values);
}

export function deleteScheduleItem(id: number) {
  return requestJson<void>(`/api/personal/schedule/${id}/`, "DELETE");
}

export function globalSearch(query: string, type = "") {
  return getJson<{ count: number; results: SearchResult[] }>("/api/personal/search/", {
    q: query,
    type: type || undefined,
  });
}

export function createBookmark(targetType: "course" | "lesson" | "resource", targetId: number) {
  return requestJson<{ id: number }>(
    "/api/personal/bookmarks/",
    "POST",
    { target_type: targetType, target_id: targetId },
  );
}

export function getBookmarks() {
  return getJson<{ count: number; results: Array<{ id: number; target_title: string; target_href: string | null }> }>(
    "/api/personal/bookmarks/",
  );
}

export function deleteBookmark(id: number) {
  return requestJson<void>(`/api/personal/bookmarks/${id}/`, "DELETE");
}
