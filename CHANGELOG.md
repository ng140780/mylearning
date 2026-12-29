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
