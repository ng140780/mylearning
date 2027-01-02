# Changelog

All significant MyLearning architecture and implementation changes are recorded here.

## Phase 0 — Architecture and project planning

Date: 2026-12-29

### Added

- Created `README.md` with project overview and future installation/run plans.
- Created `PROJECT_PROGRESS.md` to define development phases and the approval checkpoint.
- Created `ARCHITECTURE.md` with frontend, backend, API, database, and hierarchy architecture.
- Created `DATABASE_DESIGN.md` with proposed entities and reusable course relationships.
- Created `DEVELOPMENT_GUIDE.md` with development, testing, Git, naming, and documentation conventions.
- Retained `STITCH_DESIGN_AUDIT.md` as the design implementation reference.

### Inspected

- 14 exported HTML screens.
- 34 PNG asset files.
- 14 full-page PNG previews.
- `mylearning_design_system.md`.
- Existing HTML, Tailwind configuration, inline JavaScript, routes, and asset references.

### Decisions

- Frontend stack: React, TypeScript, and Vite.
- Styling: locally installed Tailwind CSS.
- Backend stack: Python and Django REST Framework.
- Database: PostgreSQL.
- API communication: REST/JSON.
- Progress will remain learner-specific and separate from canonical course content.
- Courses will be reusable through join entities.
- Academic programme hierarchies will use parent-child nodes rather than fixed qualification levels.

### Constraints

- No React application was created.
- No Django application was created.
- No dependencies were installed.
- No database migrations or tables were created.
- No files inside `design/` were modified or deleted.
- Phase 0 is awaiting approval before Phase 1.

## Phase 1 — Project foundation

Date: 2026-12-29

### Added

- Added `frontend/` as a React, TypeScript, Vite, and Tailwind application.
- Added React Router foundation routes and a Phase 1 application layout.
- Added locally configured Stitch design tokens and fonts.
- Added typed API client and backend health hook.
- Added frontend Vitest, Testing Library, lint, format, and build scripts.
- Added `backend/` as a Django REST Framework project.
- Added the `health` Django application and `/api/health/` endpoint.
- Added environment-based Django settings and CORS configuration.
- Added PostgreSQL database configuration and local database setup.
- Added `docs/`, `.gitignore`, frontend/backend environment examples,
  package lockfiles, npm dependencies, and Python requirements.

### Verification

- PostgreSQL accepts connections and the `mylearning` database is reachable.
- Django system checks pass.
- Django migrations apply successfully.
- Backend test suite passes.
- Frontend tests pass.
- Frontend lint passes.
- Frontend production build passes.
- Vite responds on port 5173.
- Django health endpoint responds with HTTP success.

### Restrictions respected

- No Stitch files were modified.
- No course, pathway, programme, quiz, assignment, or progress business models
  were created.
- No production redesign or domain UI implementation was added.

## Phase 2 — Design system and application shell

Date: 2026-12-29

### Added

- Added reusable AppShell layout components: `AppLayout`, `Sidebar`, and
  `TopBar`.
- Added reusable `Breadcrumb`, `SearchBar`, `NotificationButton`, and
  `UserProfile` components.
- Added reusable UI components for buttons, cards, badges, progress,
  form controls, tabs, accordions, modals, tables, loading, and empty states.
- Added routes for dashboard, courses, learning, lessons, pathways,
  programmes, quizzes, assignments, resources, analytics, and settings.
- Added desktop collapse, mobile slide-over, active navigation, modal,
  tabs, and accordion interactions.
- Centralized Stitch palette and typography in Tailwind theme tokens.
- Added local Fontsource and Material Symbols packages.
- Copied visual avatars and course artwork into shared frontend assets
  without changing the original `design/` directory.

### Verification

- 20 frontend route and component tests pass.
- Frontend lint passes.
- Frontend production build passes.
- Original Stitch files remain unchanged.

### Restrictions respected

- No database business models or migrations were added.
- No course, pathway, programme, quiz, assignment, or progress logic was
  implemented.
- Stitch exports were preserved and used only as visual references.

## Phase 3 — Core course domain

Date: 2026-12-29

### Added

- Added Django `Course`, `CourseSection`, `CourseTopic`, `Lesson`, and
  `LearningResource` models and migration.
- Added API catalogue/detail, section, topic, lesson, and resource viewsets.
- Added search, difficulty/status filters, pagination and ordering.
- Added course catalogue, overview and lesson player React pages.
- Added API loading, error and empty states.
- Added structured text content, code blocks, HTML5 video and placeholder video
  handling.
- Added the repeatable `load_sample_course` management command.
- Added model, relationship, API and command tests.

### Demonstration content

- The sample course contains 5 sections and 14 published lessons.
- Content is loaded under `introduction-to-web-development`.
- The command is idempotent and updates the same canonical course on repeat runs.

### Restrictions respected

- Original Stitch exports are unchanged.
- No pathway or programme models were added.
- No quiz, assignment or assessment models were added.
- No learner progress records or canonical course completion fields were added.

## Phase 4 — Learning pathways and academic programmes

Date: 2026-12-30

### Added

- Added Django `pathways` and `programmes` apps and initial migrations.
- Added reusable pathway/course joins, optional ordered stages, programme
  metadata, unlimited-depth programme nodes, and programme-node/course joins.
- Added list/detail CRUD APIs, search/filter/order/pagination, pathway course
  and stage management, programme node/course management, and ordering actions.
- Added same-programme parent validation and self/descendant cycle prevention.
- Added React pathway catalogue/detail, programme catalogue/detail, and nested
  programme structure editor screens using the shared Stitch design system.
- Added node creation/editing/removal/moving/reordering and existing-course
  assignment/removal/reordering interactions.
- Added the idempotent `load_phase4_samples` command with a Frontend Developer
  pathway, Python for Everyday Tasks pathway, Bachelor's programme, and Diploma
  programme using different configurable hierarchy shapes.
- Added backend tests for CRUD, course reuse, stages, ordering, nested
  structures, circular links, course assignment, archive behavior, and sample
  idempotency; extended route tests for the new screens.

### Design and data decisions

- Existing canonical courses are linked, never duplicated.
- The Python pathway does not include unrelated web-development content. It
  remains without course links until an appropriate Python course exists.
- Programme node type labels are data, not a hardcoded allowed hierarchy.
- No quiz, assignment, project, assessment, or learner progress behavior was
  added.
- The original Stitch exports were not modified.

## Phase 5 — Learning activities and learner progress

Date: 2026-12-30

### Added

- Added the `activities` Django app with reusable activities and explicit
  course/lesson/programme-node placements.
- Added quiz configurations, typed questions, randomized attempt order,
  learner-owned answers, automatic supported-question grading, and score
  review without exposing answer keys before submission.
- Added assignment/project submissions, attempt history, uploads with
  extension and size validation, deadlines, staff feedback, and manual grading.
- Added weighted assessment components and result calculation.
- Added per-user progress records for lessons, activities, courses, pathways,
  programmes, and programme nodes, plus synchronous rollups and analytics
  summary API.
- Added Django session login/logout, CSRF, and current-user APIs; learner
  records are isolated by the authenticated user and authoring/grading is
  staff-only.
- Connected quiz, assignment/project, lesson-completion, and progress screens
  to the backend with loading, error, empty, and success states.
- Added three activities migrations and tests for validation, grading,
  ownership, rollups, file limits, availability, and session authentication.

### Design and data decisions

- Activities and courses remain canonical reusable records; placement rows
  capture where an activity applies.
- Learner progress remains outside canonical educational content and uses
  Django's authenticated user.
- Ordinary hierarchy rollups use equal child weighting. Assessment results
  use explicit component percentages.
- Summary elapsed time includes lesson and non-assessment activity records,
  excluding assessment aggregates to prevent duplicate totals.
- Session authentication uses Django's built-in user model; registration,
  semantic short-answer grading, production media storage, and a dedicated
  React activity-authoring workflow are not part of this phase.
- No sample activity or learner credentials were created. Existing `design/`
  files remain unchanged.

### Verification

- Full Django suite: 31 tests passed.
- Frontend suite: 27 tests passed.
- Frontend TypeScript production build passed.
- Django migration drift check and system check passed.
- Frontend lint exits successfully with three existing React effect-state
  warnings in the course catalogue, course overview, and lesson player.
- Prettier passes for Phase 5-touched files. A repository-wide check still
  reports formatting differences in the original Stitch HTML exports,
  `STITCH_DESIGN_AUDIT.md`, and the untouched frontend Vite configuration.

## Phase 6 — Final integration, security and deployment preparation

Date: 2026-12-30

### Integration and access control

- Restricted pathway and programme mutations to staff accounts and filtered
  draft/archived records from public API responses.
- Filtered public course, nested curriculum, and resource responses to published
  content.
- Exposed published, currently available activity links from course, lesson,
  and programme pages without exposing quiz answers.
- Replaced the remaining My Learning and Resource Library placeholders with
  real progress and resource API screens; connected account settings and
  profile display to the current session.
- Removed fabricated notification/profile information and retained the
  Stitch-aligned top-bar interaction by linking the updates control to analytics.
- Added same-origin API behavior with Vite development proxies and CSRF-aware
  mutations. Login now rotates the CSRF token and is throttled.

### Security and operations

- Stored submissions outside public media with UUID filenames, allowlisted
  extensions, content checks, a 10 MB per-file limit, and owner-or-staff
  downloads with private/no-store response headers.
- Added allowlisted and content-checked public learning-resource uploads,
  thumbnail size limits, and regression tests for rejected active/misidentified
  uploads.
- Required production secret, database URL, and exact allowed hosts; rejected
  wildcard hosts/origins and configured secure cookies, HTTPS proxy handling,
  database connection health checks, and application logging.
- Added independent liveness/readiness endpoints. Readiness executes a
  PostgreSQL query and returns 503 when the database is unavailable.
- Added migrations for private submissions, generic resource object IDs,
  resource upload validation, and image size validation.
- Added Gunicorn plus deployment environment, Nginx, systemd, backup/restore,
  monitoring, and pre-deployment examples in `DEPLOYMENT.md` and `deployment/`.
- Added `load_demo_data` to run existing idempotent course, pathway, and
  programme seed commands in dependency order.

### Verification and limitations

- Full backend suite: 42 tests passed.
- Full frontend suite: 28 tests passed.
- Frontend production TypeScript build passed.
- Frontend lint exits successfully with three existing React effect-state
  warnings.
- Django migration drift check and system check passed.
- `manage.py check --deploy` passed using disposable production placeholders
  with HSTS explicitly enabled for the check.
- Gunicorn WSGI `--check-config` passed with disposable production settings.
- Live browser checks verified the sample course catalogue, course overview,
  lesson navigation, mobile navigation, and no horizontal overflow at 390px
  and 1366px widths. No failed API responses or page errors remained after
  final verification.
- Applied the existing pending Phase 5 migrations to the local development
  database after live testing found the missing activity tables; the course
  catalogue then loaded the sample course successfully.
- Prevented guest progress screens from requesting the private progress API
  until the session confirms authentication; covered this with a frontend
  regression test.
- No production host, DNS, TLS endpoint, backup automation, or monitoring
  service was configured. Production readiness is not claimed.

## Phase 7 — Advanced features and personalisation

Date: 2026-12-30

### Added

- Added a Django `personal` app with learner-owned `LessonNote`, generic
  `Bookmark`, and `LearningScheduleItem` models and migrations.
- Added personal notes CRUD, searchable notes, course/lesson/resource
  bookmarks, bookmark deletion, schedule CRUD, rescheduling and overdue
  filtering, and learner-scoped JSON export.
- Added global search across published courses, lessons, pathways, programmes,
  resources, activities and authenticated personal notes.
- Added personalised dashboard, learning planner, notes/bookmark library,
  global search and learner analytics React screens.
- Added category and tag fields plus category/tag filtering to learning
  resources. Added bookmark controls to course, lesson and resource screens.
- Added analytics derived from stored progress, quiz attempts and submissions,
  including explicit unavailable-data states rather than fabricated zero
  values.

### Verification

- Focused Phase 7 Django tests pass.
- Full Django suite: 48 tests pass.
- Frontend suite: 31 tests pass.
- Frontend production build passes.
- Django migration drift check and system check pass.
- Frontend lint exits successfully; existing React effect-state warnings remain,
  plus a global-search debounce effect warning.

### Restrictions respected

- No canonical course content or progress records were duplicated.
- Personal records remain owned by Django's authenticated learner.
- No deployment or additional learning domain phase was started.
- Original Stitch exports remain unchanged.

## Phase 8 — Content authoring and administration

Date: 2026-12-30

### Added

- Added staff-only course CRUD, course publication/archive/duplication,
  curriculum validation and reuse-reference APIs.
- Added staff-mutable section, topic, lesson and learning-resource viewsets.
- Added section/topic/lesson reorder and move actions.
- Added staff-only activity publish/archive/duplicate/validation/reference
  actions and submission deletion protection.
- Added the `authoring` administration dashboard API.
- Added React administration routes for the dashboard, course management,
  course curriculum editor and learning activity management.
- Added structured lesson JSON editing, course metadata editing, publish
  validation messages, reuse reference summaries and archive controls.

### Verification

- Full Django suite: 52 tests pass.
- Frontend suite: 31 tests pass.
- Frontend production build passes.
- Frontend lint passes with existing React effect-state warnings.

## Phase 9 — AI-assisted learning and content generation

Date: 2026-12-30

### Added

- Added a provider-independent `ai` Django app with disabled, mock and
  OpenAI-compatible adapters.
- Added environment-only provider configuration and safe provider status data.
- Added staff prompt templates, generation requests, generated drafts,
  validation, editing, approval/rejection and explicit import.
- Added learner-owned AI conversations with lesson/course grounding metadata
  and unavailable-provider handling.
- Added React AI provider/draft administration and learning assistant screens.

### Verification

- Full Django suite: 57 tests pass.
- Frontend suite: 32 tests pass.
- Frontend production build passes.
- Django migration drift and system checks pass.
- Frontend lint passes with existing React effect-state warnings.

### Known limitations

- The built-in hosted adapter uses the OpenAI-compatible chat-completions
  request shape; provider-specific tools, streaming and function calls are not
  implemented.
- Mock generation is deterministic and not suitable as live LMS content.
- Course-context import currently validates and creates canonical draft
  structures but does not publish or replace existing content automatically.

## Local single-user convenience

Date: 2026-12-30

- Added an opt-in local-development middleware that creates and signs in a
  staff/superuser owner account named `mylearning-owner`.
- Automatic login is enabled only with `DEBUG=true` and `AUTO_LOGIN=true`.
- Production middleware behavior is disabled by the `DEBUG=false` guard.

## Browser verification fixes

Date: 2026-12-30

- Restored full lesson read serialization after Phase 8 authoring changes, so
  direct lesson routes include course navigation, resources and activities.
- Fixed curriculum append ordering so sections, topics and lessons can be
  created alongside existing 1-based display positions.
- Fixed assignment/activity creation by restoring the `Decimal` import.
- Fixed duplicate React keys in AI chat message rendering.
- Added a local short-lived database connection default to reduce idle
  PostgreSQL connections during repeated browser/test runs.
- Removed browser-test personal records and progress after verification.
- Verified desktop and mobile route rendering, mutations and console/network
  behavior. Final backend suite: 60 tests; frontend suite: 32 tests.
- Django migration drift and system checks pass.

### Known limitations

- The rich lesson editor uses validated structured JSON blocks; it is not yet
  a full drag-and-drop rich-text WYSIWYG editor.
- Pathway and programme authoring remains available through their existing
  dedicated screens rather than duplicated controls in the dashboard.
- Activity question and assessment component management remains through the
  existing activity APIs/admin; the unified activity page provides creation,
  publication, archive and duplication controls.

## University of London BSc hierarchy

Date: 2027-01-02

- Added an idempotent `load_uol_bsc_specialisms` management command.
- Expanded the Bachelor of Computer Science programme to Year 1, Year 2 and
  Year 3.
- Added seven Level 6 specialism choices and the CM3070 final project.
- Added canonical Level 4, Level 5 and Level 6 module courses from the
  `world-class/REPL` curriculum metadata.
- Reused existing web-development and Algorithms, Part I courses where those
  modules match existing canonical course records.
- Added REPL module-resource links to the module courses.
