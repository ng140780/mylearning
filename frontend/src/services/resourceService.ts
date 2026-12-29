import { getJson } from "./apiClient";
import type { LearningResource, PaginatedResponse } from "../types/course";

export function getResources(filters: { search?: string; page?: number } = {}) {
  return getJson<PaginatedResponse<LearningResource>>(
    "/api/courses/resources/",
    filters,
  );
}
