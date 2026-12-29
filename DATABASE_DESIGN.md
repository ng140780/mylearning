# MyLearning Database Design

## Database goal

PostgreSQL will store reusable educational content and learner-specific progress. Canonical content must not be duplicated when a course appears in multiple pathways or programmes.

The design also supports the future addition of more learners without changing course or programme ownership.

## Core entities

### Learner

The learner represents a person using MyLearning.

Important fields:

- `id`
- `display_name`
- `email`
- `profile_image`
- `created_at`
- `updated_at`

Initially the application may be configured for one learner, but progress and submissions should always be learner-specific to permit multi-user support later.

### Course

A course is a reusable educational unit.

Important fields:

- `id`
- `title`
- `summary`
- `description`
- `difficulty`
- `estimated_duration`
- `status`
- `created_at`
- `updated_at`

One course can belong to many pathways and programme nodes. It should not be duplicated for each relationship.

### CourseSection

A section groups a course's content.

Important fields:

- `id`
- `course_id`
- `title`
- `description`
- `position`

Relationship:

- Many sections belong to one course.
- The course owns the canonical section content.

### CourseTopic

A topic is a thematic group inside a section.

Important fields:

- `id`
- `section_id`
- `title`
- `description`
- `position`

Relationship:

- Many topics belong to one section.

### Lesson

A lesson is the primary learning unit.

Important fields:

- `id`
- `topic_id`
- `title`
- `summary`
- `lesson_type`
- `video_url`
- `reading_content`
- `duration`
- `position`

Relationship:

- Many lessons belong to one topic.

The lesson table stores canonical lesson content. Learner completion is stored separately.

### Resource

A resource is a downloadable or linked supporting file.

Important fields:

- `id`
- `lesson_id`
- `title`
- `resource_type`
- `url`
- `position`

Relationship:

- Many resources can belong to one lesson.

## Assessment entities

### Quiz

Important fields:

- `id`
- `course_id`
- `title`
- `instructions`
- `passing_score`
- `position`

### QuizQuestion

Important fields:

- `id`
- `quiz_id`
- `prompt`
- `question_type`
- `position`

Answer options are intentionally not fully specified in Phase 0. They should be designed only after the supported quiz question types are approved.

### Assignment

Important fields:

- `id`
- `course_id`
- `title`
- `instructions`
- `due_date`
- `maximum_score`

### Project

Important fields:

- `id`
- `course_id`
- `title`
- `instructions`
- `maximum_score`

### Assessment

An assessment is a shared concept for scoring and completion rules that will require a clear later design.

For Phase 0, it is enough to keep quizzes, assignments, and projects as separate canonical entities until the requirements for a common result model are approved.

## Learning pathway architecture

### LearningPathway

Important fields:

- `id`
- `title`
- `summary`
- `description`
- `created_at`
- `updated_at`

### PathwayCourse

This join entity links a pathway to a reusable course.

Important fields:

- `id`
- `pathway_id`
- `course_id`
- `position`
- `required`

Relationships:

- A pathway has many courses.
- A course has many pathways.
- `PathwayCourse` is the many-to-many relationship.

`PathwayCourse` may store order and requirement because those values describe the pathway, not the course.

## Flexible academic programme architecture

### AcademicProgramme

Important fields:

- `id`
- `title`
- `programme_type`
- `summary`
- `description`
- `created_at`
- `updated_at`

`programme_type` is a user-facing classification, not a hardcoded database structure.

### ProgrammeNode

This entity represents every level in a custom hierarchy.

Important fields:

- `id`
- `programme_id`
- `parent_node_id`
- `title`
- `node_type`
- `description`
- `position`
- `credits`
- `completion_requirement`

Relationships:

- A programme has many programme nodes.
- A node has zero or one parent node.
- A node has many child nodes.

This is an adjacent-list/self-referencing hierarchy. It is flexible but should require service validation for cycles and cross-programme parent links.

### ProgrammeNodeCourse

This join entity links a programme node to a reusable course.

Important fields:

- `id`
- `programme_node_id`
- `course_id`
- `position`
- `credits`
- `completion_requirement`

Relationships:

- A programme node has many courses.
- A course can appear in many programme nodes.

The canonical course is never copied into the programme.

## Progress tracking architecture

## Phase 3 course implementation

The Phase 3 migration implements the canonical reusable course hierarchy:

- `Course`
- `CourseSection`
- `CourseTopic`
- `Lesson`
- `LearningResource`

`CourseSection.display_order`, `CourseTopic.display_order`, and
`Lesson.display_order` keep content sequence explicit. Database constraints
prevent duplicate display positions inside a parent. Lesson slugs are unique
within a topic, while course slugs are unique globally.

`LearningResource` uses Django generic relations so the same resource model can
attach to a course or nested content object. It stores either an uploaded file
or an external URL and supports JSON metadata.

No learner or completion foreign key is placed on these canonical models.
Learner progress will later link learner and lesson/course records outside this
course hierarchy.

## Phase 4 pathway and programme models

### LearningPathway

Implemented fields:

- `title`, unique `slug`, `description`, and `short_description`
- Optional `thumbnail`
- JSON `learning_objectives`
- `difficulty` and estimated duration in minutes
- `publication_status` (`draft`, `published`, or `archived`)
- Creation and update timestamps

### PathwayStage and PathwayCourse

`PathwayStage` is an optional named, ordered grouping owned by one pathway.
`PathwayCourse` links one existing `Course` to one pathway and stores its
display order, required flag, and optional stage. A unique constraint prevents
the same course from appearing twice in one pathway, while allowing that same
course to appear in other pathways.

### AcademicProgramme

Implemented qualification metadata includes title, unique slug, description,
configurable qualification type, JSON learning objectives, duration in
months, publication status, and timestamps.

### ProgrammeNode

Each node belongs to one programme and optionally references a parent node.
It stores a configurable `title`, `node_type`, description, and sibling order.
The adjacency-list relationship allows arbitrary hierarchy depth and does not
assume fixed year/semester/module levels. Validation ensures that parent and
child are in the same programme and prevents a node from becoming its own
ancestor.

Root sibling order and child sibling order each have database uniqueness
constraints. Reorder operations temporarily move existing sibling positions
out of the active range before assigning the requested sequence, avoiding
transient uniqueness collisions.

### ProgrammeNodeCourse

This join row references one canonical course from one programme node and
stores its order within that node. A unique pair constraint prevents duplicate
course links to the same node; a course remains reusable in other nodes and
programmes.

### Progress connection (deferred)

Phase 4 adds no learner progress columns. A later progress table should
reference the learner and canonical course or lesson. If a learner's route
through a pathway or programme matters, store that context as a separate
relationship on the learner-progress record rather than copying course
completion into `PathwayCourse` or `ProgrammeNodeCourse`.

### LearnerCourseProgress

Important fields:

- `learner_id`
- `course_id`
- `status`
- `completion_percentage`
- `started_at`
- `completed_at`
- `updated_at`

Unique constraint: one record per learner and course.

### LearnerLessonProgress

Important fields:

- `learner_id`
- `lesson_id`
- `status`
- `completed_at`

Unique constraint: one record per learner and lesson.

### LearnerQuizAttempt

Important fields:

- `learner_id`
- `quiz_id`
- `score`
- `started_at`
- `submitted_at`

A learner may have multiple attempts.

### LearnerAssignmentSubmission

Important fields:

- `learner_id`
- `assignment_id`
- `submission_text`
- `submitted_at`
- `status`
- `score`

One submission may be revised or resubmitted depending on later approved rules.

## Relationship summary

```text
Learner
  |-- LearnerCourseProgress -> Course
  |-- LearnerLessonProgress -> Lesson
  |-- LearnerQuizAttempt -> Quiz
  `-- LearnerAssignmentSubmission -> Assignment

Course
  |-- CourseSection -> CourseTopic -> Lesson -> Resource
  |-- Quiz
  |-- Assignment
  |-- Project
  |-- PathwayCourse -> LearningPathway
  `-- ProgrammeNodeCourse -> ProgrammeNode -> AcademicProgramme
```

## Constraints and indexes

During implementation, add:

- Unique constraints on many-to-many join pairs.
- Unique progress records per learner/course and learner/lesson.
- Indexes on foreign keys and frequently filtered fields.
- Indexes on `position` fields where ordered lists are returned.
- Checks for scores and percentage ranges.
- Validation preventing parent cycles in programme hierarchies.
- Validation preventing a programme node from linking to a course outside its intended programme context.

These constraints prevent duplicate relationships and inconsistent progress.
