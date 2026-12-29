import type { CourseListItem } from "./course";

export type ActivityType = "quiz" | "assignment" | "project" | "assessment";
export type ActivityStatus = "draft" | "published" | "archived";
export type QuestionType = "multiple_choice" | "true_false" | "short_answer";

export interface AnswerOption {
  id: string;
  text: string;
}

export interface QuizQuestion {
  id: number;
  prompt: string;
  question_type: QuestionType;
  answer_options: AnswerOption[];
  marks: string;
  display_order: number;
}

export interface QuizActivity {
  id: number;
  title: string;
  slug: string;
  description: string;
  instructions: string;
  activity_type: "quiz";
  publication_status: ActivityStatus;
  available_from: string | null;
  available_until: string | null;
  due_at: string | null;
  maximum_attempts: number;
  completion_requirements: Record<string, unknown>;
  quiz: {
    pass_mark: string;
    randomize_question_order: boolean;
    randomize_answer_options: boolean;
    maximum_marks: string;
    questions: QuizQuestion[];
  };
}

export interface QuizAttempt {
  id: number;
  attempt_number: number;
  status: "in_progress" | "submitted";
  question_order: number[];
  score: string | null;
  maximum_marks: string;
  passed: boolean | null;
  started_at: string;
  submitted_at: string | null;
  time_spent_seconds: number;
  answers: Array<{
    question_id: number;
    response: unknown;
    is_correct: boolean | null;
    marks_awarded: string;
    explanation: string;
  }>;
  questions: QuizQuestion[];
}

export interface LearningActivity {
  id: number;
  title: string;
  slug: string;
  description: string;
  instructions: string;
  activity_type: "assignment" | "project";
  publication_status: ActivityStatus;
  available_from: string | null;
  available_until: string | null;
  due_at: string | null;
  completion_requirements: Record<string, unknown>;
  requirements: string[];
  maximum_attempts: number;
  allow_late_submission: boolean;
  maximum_marks: string;
  placements: Array<{
    id: number;
    course: number | null;
    lesson: number | null;
    programme_node: number | null;
    display_order: number;
    required: boolean;
    weight_percent: string;
  }>;
}

export interface ActivityPlacementSummary {
  id: number;
  activity: {
    id: number;
    title: string;
    slug: string;
    activity_type: ActivityType;
    description: string;
    due_at: string | null;
    maximum_marks: string;
    assessment_id: number | null;
  };
  display_order: number;
  required: boolean;
  weight_percent: string;
}

export interface ActivitySubmission {
  id: number;
  attempt_number: number;
  submission_text: string;
  repository_url: string;
  status: "draft" | "submitted" | "graded" | "returned";
  submitted_at: string | null;
  feedback: string;
  score: string | null;
  graded_at: string | null;
  time_spent_seconds: number;
  created_at: string;
  files: Array<{
    id: number;
    download_url: string;
    original_name: string;
  }>;
}

export interface ProgressItem {
  id: number;
  target_type: string;
  target_id: number;
  target_label: string;
  status: "not_started" | "in_progress" | "completed";
  completion_percent: string;
  attempts: number;
  score: string | null;
  maximum_score: string | null;
  time_spent_seconds: number;
  target_slug: string | null;
  started_at: string | null;
  completed_at: string | null;
  updated_at: string;
}

export interface ProgressSummary {
  counts: {
    tracked: number;
    completed: number;
    in_progress: number;
    time_spent_seconds: number;
  };
  by_type: Record<string, ProgressItem[]>;
  recent: ProgressItem[];
}

export interface UserSession {
  authenticated: true;
  id: number;
  username: string;
  first_name: string;
  last_name: string;
  email: string;
  is_staff: boolean;
}

export type CurrentSession =
  UserSession | { authenticated: false; is_staff: false };

export interface CourseProgressSnapshot {
  course: CourseListItem;
  progress: ProgressItem | null;
}

export interface AssessmentDetail {
  id: number;
  activity: number;
  title: string;
  description: string;
  maximum_marks: string;
  pass_mark: string;
  components: Array<{
    id: number;
    activity: number;
    activity_title: string;
    activity_type: ActivityType;
    weight_percent: string;
    maximum_marks: string;
    display_order: number;
    required: boolean;
  }>;
  learner_result: {
    weighted_percent: number;
    available_weight_percent: number;
    components: Array<{
      activity_id: number;
      title: string;
      weight_percent: string;
      completion_percent: number;
      score: string | null;
      maximum_score: string | null;
    }>;
  } | null;
}
