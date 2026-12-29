import { getJson, requestJson } from "./apiClient";
import type { PathwayPage, LearningPathway } from "../types/pathway";

export function getPathways(
  filters: {
    search?: string;
    difficulty?: string;
    publication_status?: string;
    ordering?: string;
    page?: number;
  } = {},
) {
  return getJson<PathwayPage>("/api/pathways/", filters);
}

export function getPathway(slug: string) {
  return getJson<LearningPathway>(`/api/pathways/${encodeURIComponent(slug)}/`);
}

export function savePathway(payload: Partial<LearningPathway>, slug?: string) {
  return requestJson<LearningPathway>(
    slug ? `/api/pathways/${encodeURIComponent(slug)}/` : "/api/pathways/",
    slug ? "PATCH" : "POST",
    payload,
  );
}

export function deletePathway(slug: string) {
  return requestJson<void>(
    `/api/pathways/${encodeURIComponent(slug)}/`,
    "DELETE",
  );
}

export function addPathwayCourse(
  slug: string,
  courseId: number,
  stageId?: number,
) {
  return requestJson(
    `/api/pathways/${encodeURIComponent(slug)}/courses/`,
    "POST",
    {
      course_id: courseId,
      ...(stageId === undefined ? {} : { stage_id: stageId }),
    },
  );
}

export function createPathwayStage(
  pathwayId: number,
  title: string,
  description: string,
) {
  return requestJson("/api/pathways/stages/", "POST", {
    pathway: pathwayId,
    title,
    description,
  });
}

export function updatePathwayStage(
  stageId: number,
  payload: { title: string; description?: string },
) {
  return requestJson(`/api/pathways/stages/${stageId}/`, "PATCH", payload);
}

export function deletePathwayStage(stageId: number) {
  return requestJson<void>(`/api/pathways/stages/${stageId}/`, "DELETE");
}

export function removePathwayCourse(slug: string, linkId: number) {
  return requestJson<void>(
    `/api/pathways/${encodeURIComponent(slug)}/courses/${linkId}/`,
    "DELETE",
  );
}

export function reorderPathwayStages(slug: string, orderedStageIds: number[]) {
  return requestJson(
    `/api/pathways/${encodeURIComponent(slug)}/reorder-stages/`,
    "POST",
    { ordered_stage_ids: orderedStageIds },
  );
}

export function reorderPathwayCourses(slug: string, orderedLinkIds: number[]) {
  return requestJson(
    `/api/pathways/${encodeURIComponent(slug)}/reorder-courses/`,
    "POST",
    { ordered_link_ids: orderedLinkIds },
  );
}
