import type {
  CourseDetail,
  CourseListItem,
  Lesson,
  PaginatedResponse,
} from "../types/course";
import { getJson } from "./apiClient";

export interface CourseCatalogueFilters {
  search?: string;
  difficulty?: "beginner" | "intermediate" | "advanced" | "all";
  page?: number;
  ordering?: string;
}

export function getCourses(
  filters: CourseCatalogueFilters = {},
): Promise<PaginatedResponse<CourseListItem>> {
  return getJson<PaginatedResponse<CourseListItem>>("/api/courses/", {
    search: filters.search,
    difficulty:
      filters.difficulty && filters.difficulty !== "all"
        ? filters.difficulty
        : undefined,
    page: filters.page,
    ordering: filters.ordering,
  });
}

export function getCourse(courseSlug: string): Promise<CourseDetail> {
  return getJson<CourseDetail>(
    `/api/courses/${encodeURIComponent(courseSlug)}/`,
  );
}

export function getLesson(lessonId: string): Promise<Lesson> {
  return getJson<Lesson>(
    `/api/courses/lessons/${encodeURIComponent(lessonId)}/`,
  );
}
