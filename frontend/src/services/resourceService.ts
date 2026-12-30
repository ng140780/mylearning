import { getJson } from "./apiClient";
import type { LearningResource, PaginatedResponse } from "../types/course";

export function getResources(
  filters: {
    search?: string;
    page?: number;
    category?: string;
    tag?: string;
  } = {},
) {
  return getJson<PaginatedResponse<LearningResource>>(
    "/api/courses/resources/",
    filters,
  );
}
