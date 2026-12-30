import type { ActivityPlacementSummary } from "./activities";

export type CourseDifficulty = "beginner" | "intermediate" | "advanced";
export type PublicationStatus = "draft" | "published";

export interface LearningResource {
  id: number;
  title: string;
  description: string;
  resource_type: "document" | "video" | "link" | "image" | "code";
  file: string | null;
  file_url: string | null;
  external_url: string;
  metadata: Record<string, unknown>;
  category: string;
  tags: string[];
}

export interface LessonContentBlock {
  type: "heading" | "paragraph" | "code" | "image";
  level?: number;
  text?: string;
  code?: string;
  language?: string;
  src?: string;
  alt?: string;
  caption?: string;
}

export interface Lesson {
  id: number;
  title: string;
  slug: string;
  description: string;
  lesson_type: "text" | "video" | "mixed";
  content: LessonContentBlock[];
  video_url: string;
  duration: number;
  display_order: number;
  publication_status: PublicationStatus;
  topic_title: string;
  section_title: string;
  course_slug: string;
  course_title: string;
  previous_lesson_id: number | null;
  next_lesson_id: number | null;
  resources: LearningResource[];
  activities: ActivityPlacementSummary[];
}

export interface CourseTopic {
  id: number;
  title: string;
  description: string;
  display_order: number;
  lessons: Lesson[];
}

export interface CourseSection {
  id: number;
  title: string;
  description: string;
  display_order: number;
  topics: CourseTopic[];
}

export interface CourseListItem {
  id: number;
  title: string;
  slug: string;
  short_description: string;
  thumbnail: string | null;
  difficulty: CourseDifficulty;
  learning_objectives: string[];
  estimated_duration: number;
  publication_status: PublicationStatus;
}

export interface CourseDetail extends CourseListItem {
  description: string;
  thumbnail_url: string | null;
  created_at: string;
  updated_at: string;
  sections: CourseSection[];
  resources: LearningResource[];
  activities: ActivityPlacementSummary[];
}

export interface PaginatedResponse<TItem> {
  count: number;
  next: string | null;
  previous: string | null;
  results: TItem[];
}
