import type { CourseListItem, PaginatedResponse } from "./course";

export type ManagedPublicationStatus = "draft" | "published" | "archived";

export interface PathwayStage {
  id: number;
  title: string;
  description: string;
  display_order: number;
}

export interface PathwayCourseLink {
  id: number;
  course: CourseListItem;
  stage: PathwayStage | null;
  display_order: number;
  required: boolean;
}

export interface LearningPathway {
  id: number;
  title: string;
  slug: string;
  description: string;
  short_description: string;
  thumbnail: string | null;
  thumbnail_url?: string | null;
  learning_objectives: string[];
  difficulty: CourseListItem["difficulty"];
  estimated_duration: number;
  publication_status: ManagedPublicationStatus;
  course_count: number;
  stages?: PathwayStage[];
  course_links?: PathwayCourseLink[];
}

export type PathwayPage = PaginatedResponse<LearningPathway>;
