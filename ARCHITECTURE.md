# MyLearning Architecture

## System overview

MyLearning uses a separated React frontend and Django REST Framework backend:

```text
Browser
  |
  | HTTP/JSON
  v
React + TypeScript + Vite
  |
  | REST API
  v
Django REST Framework
  |
  | Django ORM
  v
PostgreSQL
```

React owns presentation, browser state, validation, and interaction. Django owns business rules, permissions, persistence, and database relationships. PostgreSQL stores the canonical educational domain and learner progress.

## Frontend responsibilities

The React application should preserve the Stitch design and expose pages for:

- Dashboard
- Learning activity and lesson player
- Course catalogue and course overview
- Learning pathways and pathway details
- Academic programme listings, details, and structure editing
- Resource library
- Progress and analytics
- General settings
- Quizzes and assignments

The frontend should be organised around:

- Reusable application-shell components.
- Reusable design-system components.
- Route-level page components.
- Typed API client functions.
- Typed domain models.
- Local UI state and server state.

The frontend must not contain authoritative completion rules or financial/academic calculations. It may validate forms before submission, but Django remains the source of truth.

## Backend responsibilities

The Django backend will:

- Define database models and relationships.
- Validate API input.
- Apply course completion and assessment rules.
- Enforce permissions.
- Calculate or aggregate progress.
- Prevent duplicate or invalid course-content relationships.
- Provide REST JSON responses.

The initial application may have one learner, but ownership fields and user relationships should be introduced in the domain architecture so later multi-user support does not require redesign.

## API communication

React communicates with Django through JSON HTTP requests.

Recommended conventions:

- API URLs start with `/api/`.
- Django REST Framework serializers control the response shape.
- Paginated list endpoints are used for catalogue-style screens.
- Mutations use clear HTTP methods and status codes.
- Frontend API errors are shown through user-facing states.
- Authentication is not invented as active functionality in Phase 0; it should be introduced in a later approved phase.

The frontend and backend should not share direct database access.

## Main entities

The core domain contains:

- Learner
- Course
- CourseSection
- CourseTopic
- Lesson
- Resource
- Quiz
- QuizQuestion
- Assignment
- Project
- Assessment
- LearningPathway
- PathwayCourse
- AcademicProgramme
- ProgrammeNode
- ProgrammeNodeCourse
- LearnerCourseProgress
- LearnerLessonProgress
- LearnerQuizAttempt
- LearnerAssignmentSubmission

The implemented learner identity is Django's built-in user model; learner
progress and submissions reference it through `settings.AUTH_USER_MODEL`
rather than a separate custom learner table.

The names may be refined during implementation, but the relationships must keep courses reusable.

## Database architecture

PostgreSQL stores canonical content and learner-specific progress.

Important relationships:

- A course has many sections.
- A section has many topics.
- A topic may contain many lessons.
- A lesson may have many resources.
- A quiz or assignment belongs to a course or a specific lesson/topic as a later approved domain rule.
- A learning pathway has many courses through a join entity.
- An academic programme has many flexible hierarchy nodes.
- A programme node may link to reusable courses.
- A learner can have progress for many courses and lessons.

Courses must not be physically copied into pathways or programmes. Join entities should store relationship-specific ordering or requirements.

## Flexible programme hierarchy

A fixed Bachelor or Diploma model would create duplicated database structures and prevent custom qualifications.

The programme hierarchy should therefore use a parent-child model:

```text
AcademicProgramme
  `-- ProgrammeNode
        |-- parent: optional ProgrammeNode
        |-- child ProgrammeNodes
        `-- ProgrammeNodeCourse
              `-- Course
```

The node has a user-defined title and node type, rather than a hardcoded `year`, `semester`, or `module` column. Optional credits and completion requirements are relationship or node fields.

This permits:

- Bachelor, Master, Diploma, and custom qualification structures.
- Arbitrarily nested academic units.
- Reusing the same course in multiple nodes and programmes.
- Course content remaining unchanged when a course is linked elsewhere.

## Progress tracking

Progress is learner-specific and should remain separate from reusable course content.

Recommended principle:

- `LearnerCourseProgress` stores course-level status and percentage.
- `LearnerLessonProgress` stores lesson-level completion.
- `LearnerQuizAttempt` stores quiz attempt and score.
- `LearnerAssignmentSubmission` stores submitted work and assessment status.

Course and lesson progress should not be stored on the canonical `Course` or `Lesson` model.

## Frontend route and API mapping

| UI area             | REST resource examples       |
| ------------------- | ---------------------------- |
| Dashboard           | learner dashboard summary    |
| Courses             | `/api/courses/`              |
| Course detail       | `/api/courses/:id/`          |
| Lessons             | `/api/lessons/:id/`          |
| Pathways            | `/api/pathways/`             |
| Pathway detail      | `/api/pathways/:id/`         |
| Programme detail    | `/api/programmes/:id/`       |
| Programme hierarchy | `/api/programmes/:id/nodes/` |
| Resources           | `/api/resources/`            |
| Progress            | `/api/progress/`             |
| Quizzes             | `/api/quizzes/:id/`          |
| Assignments         | `/api/assignments/:id/`      |

The exact URLs should be finalised during implementation rather than invented beyond the Phase 0 architecture.

## Deployment shape

Local development uses three separate services:

- Vite frontend development server.
- Django REST Framework development server.
- PostgreSQL database server.

For deployment preparation, Vite builds static frontend assets and Nginx serves
them while reverse-proxying `/api/` and `/admin/` to Gunicorn/Django. Django
serves collected static files and public learning-resource media through
configured directories. Learner submission media is private and is returned
only by an authenticated owner/staff download endpoint. PostgreSQL remains the
only application database. The sample Nginx/systemd configuration and
operational checklist are in `DEPLOYMENT.md`; no production host is configured.

## Known architectural problems

- Stitch navigation uses filenames that do not match the exported folder structure.
- There is no single route or component source.
- CDN Tailwind must be replaced with a local build.
- Static HTML interactions do not provide a domain model.
- Authentication and multi-user ownership must be added carefully if the first implementation starts as a single learner.

## Phase 0 constraint

No Django project, React project, migration, API endpoint, or database table
was created during Phase 0.

## Phase 1 implementation

The Phase 1 foundation implements only the application shell boundaries:

- React Router owns frontend routes.
- `AppLayout` owns the common top-level page structure.
- `apiClient` owns the backend origin and JSON response behavior.
- `useBackendHealth` owns the health-request browser state.
- Django URL configuration exposes the foundation health application.
- Environment variables control Django secrets, database connection, allowed
  hosts, and CORS origins.

No business model or domain API is active in this phase.

## Phase 2 implementation

Phase 2 is presentation-only:

- `AppLayout` composes the shared shell around routed pages.
- `Sidebar` owns desktop collapse and mobile slide-over presentation.
- `TopBar` composes breadcrumbs, search, notifications, and profile controls.
- Shared UI primitives live in `frontend/src/components/`.
- Route parameters are declared so future detail pages can reuse the route
  ownership without introducing business APIs.

The Phase 2 pages are placeholders. They demonstrate the shell and common
interactions but do not read or mutate Django domain data.

## Phase 3 implementation

The `courses` Django app owns canonical reusable course content. Course
sections, topics and lessons are ordered child records. Learning resources use
generic relations so they can belong to a course or nested course content.

DRF read-only viewsets expose catalogue and detail representations. The
catalogue uses compact fields, while course detail serialization nests sections,
topics and lessons. Lesson API responses include course and previous/next
lesson metadata for navigation.

React course pages use typed API services. Loading, error and empty states are
rendered in the same page shell. Canonical lesson content is represented by
ordered JSON content blocks, allowing text, headings, code, images and future
block types without storing HTML fragments.

## Phase 4 implementation

The `pathways` and `programmes` Django apps add independent ways to organize
canonical courses:

- `LearningPathway` owns pathway metadata and links to courses through
  `PathwayCourse`. The join row owns sequence, required/optional status, and an
  optional `PathwayStage`; course records and lesson content are not copied.
- `AcademicProgramme` owns qualification metadata. `ProgrammeNode` is a
  self-referencing parent-child hierarchy with a configurable `node_type`,
  display label, and order. The hierarchy is not restricted to a set number of
  levels or academic vocabulary.
- `ProgrammeNodeCourse` links an existing course to the relevant programme
  node and stores order for that particular relationship.

Django serializers validate API input; viewsets own catalogue filters and
relationship actions; focused service logic moves nodes while preserving
sibling-order constraints. Node validation rejects a parent from another
programme and rejects self/descendant cycles. Database uniqueness constraints
protect relationship pairs and sibling/link ordering when API validation is
bypassed.

The API is under `/api/pathways/` and `/api/programmes/`. Catalogues use DRF
pagination, search, ordering, and filters. Relationship changes are explicit
actions so course reuse and ordering remain visible in API behavior.

React owns forms and interaction state for pathway and programme pages. The
programme editor loads the nested structure and existing course catalogue,
then submits node and course-link mutations. Django remains authoritative for
hierarchy validation and persistence. Loading, error, and empty states are
handled in the routed pages.

The sample content command creates demonstration pathways and two different
programme hierarchies. It never creates or duplicates a course. When no
Python-specific course exists, the Python pathway is intentionally left
without a course link instead of associating unrelated web-development
content.

Phase 5 adds learner-owned progress records; the implementation details below
supersede the earlier proposed per-entity progress tables.

## Phase 5 implementation

The `activities` Django application owns canonical activity definitions,
attempts/submissions, assessment rules, and user-specific progress:

- `LearningActivity` stores reusable quiz, assignment, project, or assessment
  content. `ActivityPlacement` associates it with exactly one course, lesson,
  or programme node and stores relationship-specific order, requirement, and
  weight. The content is not copied when reused.
- `QuizConfiguration` and `QuizQuestion` store quiz rules and answer keys.
  Learner-facing serializers exclude correct answers and explanations before
  submission. `QuizAttempt` persists the learner's randomized question and
  option order so retries and review use the same presentation; `QuizAnswer`
  stores the response and grading result.
- `ActivitySubmission` stores learner-owned drafts and submissions, with
  `SubmissionFile` rows for validated uploaded files. Staff grading records
  the reviewer, marks, feedback, and graded timestamp.
- `Assessment` combines reusable quiz/assignment/project activities through
  weighted `AssessmentComponent` links instead of requiring a fixed
  assessment structure.
- `ProgressRecord` belongs to Django's authenticated user and points to a
  canonical target through a content-type/object-id pair. Its generic relation
  keeps learner state out of reusable content tables; the supported target
  models are validated and content deletion cascades through `GenericRelation`.

The API is available under `/api/activities/`, `/api/progress/`, and
`/api/auth/`. Published, currently available activities can be read without
logging in. Quiz attempts, submissions, and all progress reads/writes require
session authentication. Activity authoring and grading require a staff
account. The frontend sends session cookies and CSRF tokens; Django remains the
authority for permissions, answer validation, grading, and completion rules.

Progress is written on lesson completion, quiz submission, assignment
submission, and staff grading. Rollups are synchronously derived from
published/required children: lesson/activity to topic, topic to section,
section to course, required courses to pathway, and configured course/node
children to programme nodes and programmes. Ordinary hierarchy children
contribute equally. Assessment results instead use each component's percentage
weight; a missing component score contributes zero and a required component
must be complete before the assessment can be complete.

Time is recorded for lessons and individual quiz/submission activity records.
Dashboard totals exclude aggregate assessment time to avoid counting the same
component activity twice. `GET /api/progress/summary/` returns per-type
progress, totals, and recent records; course, pathway, and programme detail
pages locate the learner's record by its target type and ID.

## Current scope boundary

Phase 6 hardening and deployment preparation
--------------------------------------------

- Session login/logout use CSRF protection. Login is rate-limited, rotates the
  CSRF token, and returns a small session status payload. Mutating API requests
  require the session cookie and CSRF header.
- Public content APIs expose published records and staff-only mutations.
  Learner progress and submissions are filtered by the authenticated user;
  submission files use private storage and an owner/staff download endpoint.
- Public resource files and thumbnails have upload allowlists/size limits.
  Production requires an explicit secret, database URL, and allowed host list;
  wildcard hosts and credentialed wildcard CORS are rejected. Secure cookies
  and HTTPS redirect defaults are enabled when `DEBUG` is false.
- `/api/health/live/` is a liveness probe. `/api/health/ready/` also verifies
  the PostgreSQL connection.
- Vite proxies `/api/` and `/media/` to Django during development. In
  deployment, Nginx serves the frontend bundle and reverse-proxies Django.
  HSTS is deliberately opt-in until HTTPS and the host/subdomain policy have
  been confirmed.
- My Learning, resource library, account settings, and activity links on
  course/lesson/programme pages now use API/session data rather than fabricated
  screen content.

The project is not deployed or claimed production-ready. No production domain,
TLS endpoint, backup automation, external monitoring, malware scanning, or
durable object storage has been configured. Account registration/password
recovery and a dedicated React activity-authoring workflow remain out of
scope; staff use Django admin or the protected APIs to author and grade.

## Phase 7 personalisation implementation

The `personal` Django app owns learner-specific notes, bookmarks, schedules,
search behavior and export endpoints. It does not copy or own canonical
educational content:

- `LessonNote` belongs to a learner and a canonical `Lesson`.
- `Bookmark` uses a generic content reference limited to lessons, courses and
  learning resources. A unique learner/content/object constraint prevents
  duplicate bookmarks.
- `LearningScheduleItem` belongs to a learner and may optionally reference a
  course, lesson or resource.
- Analytics read existing `ProgressRecord`, quiz attempt and submission rows.
  They do not maintain a second analytics database.
- Personal data export returns JSON for the authenticated learner only.

Global search combines published public domain records with authenticated
learner notes. Search never crosses learner boundaries. React routes use
`/notes`, `/planner`, `/search`, the personalised `/dashboard`, and
`/analytics` for these capabilities.

## Phase 8 authoring implementation

The existing `courses`, `pathways`, `programmes`, and `activities` apps remain
authoritative for reusable content. Phase 8 adds staff mutations and
administration aggregation rather than introducing a second copy of that data.

- Courses and their section/topic/lesson hierarchy are staff-mutable through
  DRF viewsets. Move and reorder actions update relationship positions while
  preserving canonical records.
- Course and activity actions provide publish, archive, duplicate, validation,
  and reuse-reference views.
- The `authoring` app provides a staff-only dashboard that aggregates counts,
  publication states, recent edits and attention findings.
- React administration routes use `StaffOnly` so the UI and API both require
  an authenticated staff user.
- Deletion is guarded where learner progress or reusable relationships exist.
  Archived and draft states preserve canonical data instead of silently
  deleting learner-facing history.

## Phase 9 AI integration

The `ai` Django app provides an optional provider boundary. It owns prompt
templates, generation requests, generated drafts, assistant conversations and
provider metadata. Credentials are read only from Django environment variables
and are never serialized or sent to the React application.

- `DisabledProvider` keeps AI unavailable without affecting the LMS.
- `MockProvider` provides deterministic mocked responses for tests and local
  demonstrations.
- `OpenAICompatibleProvider` calls an OpenAI-style `/chat/completions`
  endpoint configured by `AI_API_BASE_URL`, `AI_API_KEY`, `AI_MODEL`, and a
  timeout. Additional hosted or local providers can be adapters rather than
  changes to core LMS code.
- Generation requests retrieve course, lesson, pathway or programme context
  through read-only Django queries.
- Generated drafts remain draft records until staff preview, edit, validation,
  approval and explicit import.
- Import creates canonical draft content or reuses an existing matching course
  instead of duplicating it.
- Assistant responses include course-grounded metadata for lesson conversations
  and explicitly mark unavailable providers or general-knowledge context.

## University of London BSc hierarchy

The Bachelor of Computer Science programme uses the existing unlimited-depth
`ProgrammeNode` hierarchy rather than a fixed qualification schema:

- Year 1 contains the common Level 4 module nodes.
- Year 2 contains the common Level 5 module nodes.
- Year 3 contains a `Specialism Choice` node.
- The choice node contains named `Specialism` nodes for Web and Mobile
  Development, Virtual Reality, Games Development, Physical Computing and the
  Internet of Things, Data Science, Machine Learning and Artificial
  Intelligence, and User Experience.
- Each specialism contains its Level 6 module nodes.
- Year 3 also contains the Final Project node.

Specialism modules link to canonical `Course` records. Existing web and
algorithms courses are reused rather than copied when a Level 4 module maps
to an existing course. The idempotent
`load_uol_bsc_specialisms` command replaces the existing sample Bachelor
course hierarchy and retains the reusable course records.
