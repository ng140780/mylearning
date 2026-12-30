import { getJson, requestJson } from "./apiClient";
import type { CourseDetail, CourseListItem, Lesson } from "../types/course";

export interface AdministrationDashboard {
  totals: Record<string, number>;
  publication: Record<string, number>;
  recent: Array<{ id: number; title: string; type: string; updated_at: string }>;
  attention: {
    courses: Array<{ id: number; title: string; issues: string[] }>;
    lessons: Array<{ id: number; title: string; issues: string[] }>;
    quizzes: Array<{ id: number; title: string; issues: string[] }>;
  };
}

export interface CourseWriteValues {
  title: string;
  slug?: string;
  description: string;
  short_description: string;
  difficulty: "beginner" | "intermediate" | "advanced";
  learning_objectives: string[];
  estimated_duration: number;
  publication_status: "draft" | "published" | "archived";
}

export function getAdministrationDashboard() {
  return getJson<AdministrationDashboard>("/api/authoring/dashboard/");
}

export function getAuthoringCourses(search = "") {
  return getJson<{ count: number; results: CourseListItem[] }>(
    "/api/courses/",
    { search },
  );
}

export function getCourseForAuthoring(slug: string) {
  return getJson<CourseDetail>(`/api/courses/${encodeURIComponent(slug)}/`);
}

export function createCourse(values: CourseWriteValues) {
  return requestJson<CourseListItem>("/api/courses/", "POST", values);
}

export function updateCourse(slug: string, values: Partial<CourseWriteValues>) {
  return requestJson<CourseListItem>(
    `/api/courses/${encodeURIComponent(slug)}/`,
    "PATCH",
    values,
  );
}

export function publishCourse(slug: string) {
  return requestJson<CourseDetail>(
    `/api/courses/${encodeURIComponent(slug)}/publish/`,
    "POST",
  );
}

export function archiveCourse(slug: string) {
  return requestJson<CourseDetail>(
    `/api/courses/${encodeURIComponent(slug)}/archive/`,
    "POST",
  );
}

export function duplicateCourse(slug: string) {
  return requestJson<CourseDetail>(
    `/api/courses/${encodeURIComponent(slug)}/duplicate/`,
    "POST",
  );
}

export function validateCourse(slug: string) {
  return getJson<{ valid: boolean; issues: string[] }>(
    `/api/courses/${encodeURIComponent(slug)}/validate_content/`,
  );
}

export function getCourseReferences(slug: string) {
  return getJson<{
    pathways: Array<{ id: number; title: string; slug: string }>;
    programme_nodes: Array<{ id: number; title: string; programme: string }>;
    activities: Array<{ id: number; title: string; slug: string }>;
  }>(`/api/courses/${encodeURIComponent(slug)}/references/`);
}

export function createSection(values: {
  course: number;
  title: string;
  description: string;
  display_order: number;
}) {
  return requestJson<{ id: number }>(
    "/api/courses/sections/",
    "POST",
    values,
  );
}

export function updateSection(id: number, values: { title?: string; description?: string }) {
  return requestJson<{ id: number }>(
    `/api/courses/sections/${id}/`,
    "PATCH",
    values,
  );
}

export function deleteSection(id: number) {
  return requestJson<void>(`/api/courses/sections/${id}/`, "DELETE");
}

export function reorderSections(courseId: number, orderedIds: number[]) {
  return requestJson<unknown[]>(
    "/api/courses/sections/reorder/",
    "POST",
    { course: courseId, ordered_ids: orderedIds },
  );
}

export function createTopic(values: {
  section: number;
  title: string;
  description: string;
  display_order: number;
}) {
  return requestJson<{ id: number }>("/api/courses/topics/", "POST", values);
}

export function updateTopic(id: number, values: { title?: string; description?: string; section?: number }) {
  return requestJson<{ id: number }>(`/api/courses/topics/${id}/`, "PATCH", values);
}

export function moveTopic(id: number, sectionId: number) {
  return requestJson<{ id: number }>(
    `/api/courses/topics/${id}/move/`,
    "POST",
    { section: sectionId },
  );
}

export function deleteTopic(id: number) {
  return requestJson<void>(`/api/courses/topics/${id}/`, "DELETE");
}

export function reorderTopics(sectionId: number, orderedIds: number[]) {
  return requestJson<unknown[]>(
    "/api/courses/topics/reorder/",
    "POST",
    { section: sectionId, ordered_ids: orderedIds },
  );
}

export function createLesson(values: {
  topic: number;
  title: string;
  slug?: string;
  description: string;
  lesson_type: "text" | "video" | "mixed";
  content: Array<Record<string, unknown>>;
  video_url: string;
  duration: number;
  display_order: number;
  publication_status: "draft" | "published" | "archived";
}) {
  return requestJson<Lesson>("/api/courses/lessons/", "POST", values);
}

export function updateLesson(
  id: number,
  values: Partial<{
    topic: number;
    title: string;
    slug: string;
    description: string;
    lesson_type: "text" | "video" | "mixed";
    content: Array<Record<string, unknown>>;
    video_url: string;
    duration: number;
    display_order: number;
    publication_status: "draft" | "published" | "archived";
  }>,
) {
  return requestJson<Lesson>(`/api/courses/lessons/${id}/`, "PATCH", values);
}

export function moveLesson(id: number, topicId: number) {
  return requestJson<Lesson>(
    `/api/courses/lessons/${id}/move/`,
    "POST",
    { topic: topicId },
  );
}

export function deleteLesson(id: number) {
  return requestJson<void>(`/api/courses/lessons/${id}/`, "DELETE");
}

export function reorderLessons(topicId: number, orderedIds: number[]) {
  return requestJson<Lesson[]>(
    "/api/courses/lessons/reorder/",
    "POST",
    { topic: topicId, ordered_ids: orderedIds },
  );
}
