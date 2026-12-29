import type { CourseListItem } from "./course";
import type { ActivityPlacementSummary } from "./activities";
import type { ManagedPublicationStatus } from "./pathway";

export interface ProgrammeCourseLink {
  id: number;
  course: CourseListItem;
  display_order: number;
}

export interface ProgrammeNode {
  id: number;
  parent: number | null;
  title: string;
  node_type: string;
  description: string;
  display_order: number;
  children: ProgrammeNode[];
  courses: ProgrammeCourseLink[];
  activities: ActivityPlacementSummary[];
}

export interface AcademicProgramme {
  id: number;
  title: string;
  slug: string;
  description: string;
  qualification_type: string;
  learning_objectives: string[];
  duration: number;
  publication_status: ManagedPublicationStatus;
  node_count: number;
  course_count: number;
  structure?: ProgrammeNode[];
}
