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
