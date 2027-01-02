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

Implementation note: learner ownership currently references Django's built-in
`auth.User` through `settings.AUTH_USER_MODEL`; there is no separate custom
Learner table. Account registration and recovery are not implemented.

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

### Progress connection (Phase 4 plan; implemented differently in Phase 5)

Phase 4 added no learner progress columns. Phase 5 uses one user-owned
`ProgressRecord` table, described below, rather than the separate progress
tables proposed in the initial design. Course completion is never copied into
`PathwayCourse` or `ProgrammeNodeCourse`.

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

## Phase 5 learning activity schema

The separate learner entities above are the initial Phase 0 proposal. Phase 5
implements `QuizAttempt`, `ActivitySubmission`, and `ProgressRecord` instead;
the actual schema follows.

### LearningActivity and ActivityPlacement

`LearningActivity` is the canonical definition for a quiz, assignment,
practical project, or assessment. It stores title/slug, instructions,
availability dates, publication status, JSON completion requirements,
maximum attempts, late-submission rules, and maximum marks.

`ActivityPlacement` associates an activity with exactly one of:

- A reusable `Course`.
- A specific `Lesson`.
- A flexible `ProgrammeNode`.

The placement row owns display order, whether the activity is required, and
its optional weight. Database checks require one target and keep a weight in
the 0–100 range. This separates where an activity is used from the activity
content itself. A pathway obtains activity progress through its required
courses rather than copying activity placements.

### QuizConfiguration, QuizQuestion, QuizAttempt, and QuizAnswer

- `QuizConfiguration` is a one-to-one extension for a quiz activity. It stores
  the passing mark and whether questions and answer options are randomized.
- `QuizQuestion` stores prompt, supported question type, JSON answer options,
  private correct answer, explanation, marks, and order. Validation checks
  option identifiers and correct-answer shape for multiple choice,
  true/false, and short-answer questions.
- `QuizAttempt` belongs to a learner and quiz and stores attempt number,
  persisted question/option order, score, status, timestamps, and elapsed
  seconds. A uniqueness constraint prevents duplicate attempt numbers per
  learner/quiz.
- `QuizAnswer` stores each response, correctness, and awarded marks. Its
  uniqueness constraint permits one answer per question per attempt.

Learner serializers never include the correct answer. Explanations are
returned with answer review only after the attempt is submitted.

### Assessment and AssessmentComponent

An `Assessment` is the assessment-typed `LearningActivity` plus a one-to-one
assessment configuration with maximum and passing marks. `AssessmentComponent`
references an existing quiz, assignment, or project and stores its weight,
maximum marks, required flag, and position. Component activities remain
independently reusable. Component weights are validated not to exceed 100%;
assessment percentage is the sum of each component's score ratio multiplied
by its configured percentage.

### ActivitySubmission and SubmissionFile

`ActivitySubmission` belongs to a learner and assignment/project activity.
Each submission stores its attempt number, text, repository URL, status,
submission time, score, feedback, grading user/time, and elapsed seconds.
The unique learner/activity/attempt constraint prevents duplicate submission
numbers. `SubmissionFile` stores upload path and original filename; validation
limits files to 10 MB and a documented extension allow-list.

### ProgressRecord

`ProgressRecord` links a Django user to a supported content object using
`ContentType` plus `object_id`. It records status, percentage, attempts,
score/max score, time, and lifecycle timestamps. A unique constraint prevents
duplicate learner/target records; an index supports learner status and target
lookups. Generic relations on courses, sections, topics, lessons, pathways,
programmes, nodes, and activities remove their dependent progress rows when
canonical content is deleted. Validation limits target models to supported
learning entities.

The generic reference avoids learner-progress columns on canonical content.
The Phase 5 unique key is one record per learner and target. Programme/pathway
context comes from hierarchy rollups, not duplicated course records.

### Progress calculation and constraints

Lesson completion, activity submission/grading, and quiz submission write
leaf progress. Aggregates are recalculated from published lessons, required
activities, pathway course links, and programme node/course links. Sibling
items contribute equally to ordinary hierarchy percentages; assessments use
their explicit component weights. Lesson and non-assessment activity seconds
are used for dashboard totals so assessment rollups do not double-count time.

API writes additionally enforce user ownership, availability, attempt limits,
deadlines, file limits, score bounds, and staff-only authoring/grading.

## Phase 6 security and storage decisions

- `LearningResource` remains generic course/section/topic/lesson content.
  Public API responses only include resources reachable through published
  content. Staff uploads are allowlisted, validated against basic file
  signatures/content, and limited to 50 MB. HTML/SVG uploads are rejected so a
  public resource cannot become same-origin active content.
- Course and pathway thumbnail fields use Django image validation and a 10 MB
  maximum. Their generated media paths are public application artwork.
- `SubmissionFile` uses a deconstructible `PrivateSubmissionStorage` rooted at
  `PRIVATE_MEDIA_ROOT`, outside `MEDIA_ROOT`. The API returns a protected
  `download_url` instead of a raw file URL. Downloads require the owning
  learner's session or a staff session and set private/no-store and nosniff
  response headers.
- Submission files are restricted to PDF, plain text/Markdown, ZIP, selected
  source formats, and PNG/JPEG, with content checks and a 10 MB per-file
  limit. A deployment must not publish the private-media directory through
  Nginx or another static file server.
- `ProgressRecord` API serialization includes a target slug when the target
  supports one, allowing the frontend to link back to canonical learning
  content without duplicating learner state.
- Django migrations capture the resource `object_id` width, private storage,
  safe upload validators, and public thumbnail size validators. A fresh test
  database applies the complete migration chain as part of the backend tests.

The private storage backend is local filesystem storage. Production operators
must configure filesystem permissions and backup/restore procedures; object
storage, malware scanning, and automated retention are not implemented.

## Phase 7 personal learning schema

`LessonNote` belongs to a learner and canonical `Lesson`, and stores an optional
title, body, and timestamps. `Bookmark` belongs to a learner and generic
references limited to `Course`, `Lesson`, or `LearningResource`; a unique
constraint prevents duplicate learner/object bookmarks.

`LearningScheduleItem` belongs to a learner and stores title, notes, target
date, planned/actual minutes, and status. An optional generic target can
reference a course, lesson or resource. Both target fields must be present or
both absent. Schedules remain separate from canonical progress and can refer
to the same educational object without duplicating it.

`LearningResource` also stores a category and JSON tag list for discovery.
Categories and tags are metadata only; they do not create duplicate resources
or change existing public-file validation.

## Phase 8 authoring and reuse protection

Course and activity duplication create new draft records and copy editable
structure without copying learner progress or submissions. Published content
uses existing canonical models and publication statuses. Deletion of reused
courses, lessons, topics or submitted activities is guarded at the API layer.

## Phase 9 AI schema

`PromptTemplate` stores reusable staff instructions and purpose names.

`AIGenerationRequest` belongs to the staff requester and stores purpose,
instructions, source context, provider/model metadata, status and safe error
text. Provider credentials are not fields.

`AIGeneratedDraft` belongs to one generation request and stores original
provider JSON plus editable JSON, validation issues, approval status and
optional import target/ID. It never changes canonical LMS publication status
by itself.

`AIConversation` belongs to a learner and optionally references a lesson.
`AIConversationMessage` stores role, content, grounding metadata and provider
metadata. Message references remain learner-owned and do not modify canonical
lesson or course records.

## Phase 8 authoring and reuse protection

Phase 8 does not add duplicate canonical content tables. Course, section,
topic, lesson, resource, activity, pathway and programme rows remain in their
existing apps. Archival is represented with existing publication-status
choices where supported; the course and lesson models now include an archived
choice.

Duplication actions create a new draft row and copy the source curriculum or
activity structure. They do not copy learner progress, quiz attempts,
submissions or personal schedules. Course duplication copies the curriculum
hierarchy and draft lesson status. Activity duplication copies activity
configuration and placement structure without copying learner submissions.

Deletion protection is application-level:

- Courses used by pathways, programme nodes or activity placements cannot be
  deleted through the authoring API.
- Lessons with progress or activity placements cannot be deleted.
- Topics and sections containing lessons with progress cannot be deleted.
- Activities with learner submissions cannot be deleted.

## University of London BSc hierarchy

The Bachelor of Computer Science programme is stored through the existing
self-referencing `ProgrammeNode` model:

- Root: `Year 1`, `Year 2`, `Year 3`
- Year 1: Level 4 module nodes
- Year 2: Level 5 module nodes
- Year 3: a `Specialism Choice` node
- The choice node: one `Specialism` node per named route
- Specialism nodes: Level 6 `Module` nodes
- Year 3: `CM3070 Final Project`

Canonical Level 4, Level 5 and Level 6 module metadata is stored as `Course`
records. `ProgrammeNodeCourse` join rows associate those reusable modules with
years, specialisms and the final project. Existing web-development and
Algorithms, Part I courses are reused as module links where the names match;
module content is not copied.
