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

| UI area | REST resource examples |
|---|---|
| Dashboard | learner dashboard summary |
| Courses | `/api/courses/` |
| Course detail | `/api/courses/:id/` |
| Lessons | `/api/lessons/:id/` |
| Pathways | `/api/pathways/` |
| Pathway detail | `/api/pathways/:id/` |
| Programme detail | `/api/programmes/:id/` |
| Programme hierarchy | `/api/programmes/:id/nodes/` |
| Resources | `/api/resources/` |
| Progress | `/api/progress/` |
| Quizzes | `/api/quizzes/:id/` |
| Assignments | `/api/assignments/:id/` |

The exact URLs should be finalised during implementation rather than invented beyond the Phase 0 architecture.

## Deployment shape

The initial implementation can use two separate development servers:

- Vite frontend development server.
- Django REST Framework development server.
- PostgreSQL database server.

The frontend can later be built as static assets and served by a web server or Django, but this decision is deferred until a deployment target exists.

## Known architectural problems

- Stitch navigation uses filenames that do not match the exported folder structure.
- There is no single route or component source.
- CDN Tailwind must be replaced with a local build.
- Static HTML interactions do not provide a domain model.
- Authentication and multi-user ownership must be added carefully if the first implementation starts as a single learner.

## Phase 0 constraint

No Django project, React project, migration, API endpoint, or database table is created in this phase.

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

Learner progress is still not implemented. Future progress should refer to a
learner and canonical course/lesson, with pathway/programme context modeled
separately where needed; it must not be stored on course, pathway, programme,
or node content records.
