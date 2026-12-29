import { getJson, requestJson } from "./apiClient";
import type { PaginatedResponse } from "../types/course";
import type { AcademicProgramme, ProgrammeNode } from "../types/programme";

export function getProgrammes(
  filters: {
    search?: string;
    qualification_type?: string;
    publication_status?: string;
    ordering?: string;
    page?: number;
  } = {},
) {
  return getJson<PaginatedResponse<AcademicProgramme>>(
    "/api/programmes/",
    filters,
  );
}

export function getProgramme(slug: string) {
  return getJson<AcademicProgramme>(
    `/api/programmes/${encodeURIComponent(slug)}/`,
  );
}

export function saveProgramme(
  payload: Partial<AcademicProgramme>,
  slug?: string,
) {
  return requestJson<AcademicProgramme>(
    slug ? `/api/programmes/${encodeURIComponent(slug)}/` : "/api/programmes/",
    slug ? "PATCH" : "POST",
    payload,
  );
}

export function deleteProgramme(slug: string) {
  return requestJson<void>(
    `/api/programmes/${encodeURIComponent(slug)}/`,
    "DELETE",
  );
}

export function createProgrammeNode(payload: {
  programme_id: number;
  parent_id: number | null;
  title: string;
  node_type: string;
  description: string;
}) {
  return requestJson<ProgrammeNode>("/api/programmes/nodes/", "POST", payload);
}

export function updateProgrammeNode(
  id: number,
  payload: Partial<ProgrammeNode> & {
    parent_id?: number | null;
    programme_id?: number;
  },
) {
  return requestJson<ProgrammeNode>(
    `/api/programmes/nodes/${id}/`,
    "PATCH",
    payload,
  );
}

export function deleteProgrammeNode(id: number) {
  return requestJson<void>(`/api/programmes/nodes/${id}/`, "DELETE");
}

export function reorderProgrammeNodes(
  slug: string,
  parentId: number | null,
  orderedNodeIds: number[],
) {
  return requestJson(
    `/api/programmes/${encodeURIComponent(slug)}/reorder-nodes/`,
    "POST",
    { parent_id: parentId, ordered_node_ids: orderedNodeIds },
  );
}

export function addCourseToProgrammeNode(nodeId: number, courseId: number) {
  return requestJson(`/api/programmes/nodes/${nodeId}/courses/`, "POST", {
    course_id: courseId,
  });
}

export function removeCourseFromProgrammeNode(nodeId: number, linkId: number) {
  return requestJson<void>(
    `/api/programmes/nodes/${nodeId}/courses/${linkId}/`,
    "DELETE",
  );
}

export function reorderProgrammeCourses(
  nodeId: number,
  orderedLinkIds: number[],
) {
  return requestJson(
    `/api/programmes/nodes/${nodeId}/reorder-courses/`,
    "POST",
    { ordered_link_ids: orderedLinkIds },
  );
}
