# MyLearning Project Progress

## Current phase

**Phase 5: Learning activities and learner progress**

Status: **Implementation and verification complete — awaiting approval before Phase 6**

Phase 2 Git checkpoint: `333ba7a feat: implement Phase 2 design shell and navigation`
Phase 3 Git checkpoint: `b18e210 feat: implement Phase 3 course management and learning experience`

Phase 5 implementation and verification are complete. The requested Git
checkpoint is included with this phase. The original `design/` exports remain
unchanged.

## Development phases

1. **Phase 0 — Architecture and project planning**
   - Inspect the Stitch design exports.
   - Document architecture and database relationships.
   - Define development and testing workflows.
   - Create project planning documents.

2. **Phase 1 — Project foundation**
   - Initialise the React/Vite/TypeScript frontend.
   - Initialise the Django REST Framework backend.
   - Configure PostgreSQL and environment variables.
   - Establish initial shared routes and health/API checks.

3. **Phase 2 — Design system and application shell**
   - Extract the Stitch colours, typography, spacing, and component patterns.
   - Build reusable navigation and layout components.
   - Preserve the 256px/72px sidebar behaviour and responsive drawer.

4. **Phase 3 — Core course domain**
   - Implement reusable course, section, topic, lesson, resource, and media models.
   - Build catalogue and course overview pages.
   - Build the lesson player.

5. **Phase 4 — Pathways and programmes**
   - Implement pathway-course relationships.
   - Implement flexible, non-fixed programme hierarchies.
   - Build programme detail and structure editor screens.

6. **Phase 5 — Learning activities and progress**
   - Implement quizzes, assignments, projects, and assessments.
   - Implement learner progress and completion records.
   - Build analytics and dashboard views.

7. **Phase 6 — Quality, deployment, and documentation**
   - Expand tests and accessibility checks.
   - Review production configuration.
   - Complete deployment documentation.

## Completed tasks

- Inspected all 14 exported HTML screens.
- Inspected 34 PNG assets and 14 full-page previews.
- Reviewed `mylearning_design_system.md`.
- Confirmed that no existing frontend framework or build manifest is present.
- Confirmed that Tailwind is currently loaded through a CDN in the exports.
- Documented screens, components, design tokens, navigation, route gaps, and technical risks in `STITCH_DESIGN_AUDIT.md`.
- Created the Phase 0 README and architecture documentation.
- Confirmed that `design/` has not been modified.
- Initialised React, TypeScript, Vite, Tailwind, and Vitest in `frontend/`.
- Added React Router and the Phase 1 route/health foundation.
- Added typed API service, health hook, design tokens, and reusable app layout.
- Initialised Django 5.2, Django REST Framework, CORS, environment settings,
  and PostgreSQL database configuration in `backend/`.
- Created a public `/api/health/` endpoint.
- Ran Django migrations against PostgreSQL.
- Added frontend and backend tests.
- Created `docs/`, root `.gitignore`, environment examples, and lock/manifests.
- Verified frontend test, lint, build, backend test, migration check, and servers.
- Added reusable React components for the application shell, navigation,
  typography, cards, badges, progress, form controls, tabs, accordions,
  modals, tables, loading, and empty states.
- Added all Phase 2 route patterns for the 14 Stitch screen areas.
- Added desktop, collapsed, and mobile sidebar navigation.
- Added responsive top bar, breadcrumbs, search, notifications, and profile
  controls.
- Moved shared avatar and course artwork copies into frontend shared assets.
- Replaced external Google font and Tailwind dependencies with local packages.
- Added route, modal, sidebar, tabs, accordion, and 404 tests.
- Created the Django `courses` app, canonical hierarchy models, and migration.
- Added course catalogue/detail/section/topic/lesson/resource REST endpoints.
- Added search, difficulty/status filtering, pagination, and ordering.
- Added catalogue, course overview, and lesson player API integration.
- Added structured text content and HTML5/placeholder video states.
- Added repeatable `load_sample_course` management command.
- Loaded the 5-section, 14-lesson demonstration course locally.
- Added 9 backend course/health tests and 22 frontend route/component tests.
- Added the `pathways` and `programmes` Django applications and initial migrations.
- Added pathway, optional stage, course-link, programme, hierarchical node, and
  programme-node course-link models with ordering constraints and reuse of
  canonical course rows.
- Added searchable, filterable, paginated pathway/programme catalogues and
  APIs for CRUD, course association, and reordering.
- Added cross-programme parent validation and prevention of programme-node
  cycles.
- Added frontend pathway catalogue/detail, programme catalogue/detail, and
  nested structure editor screens using existing shared UI components.
- Added pathway stage management and ordering; added course assignment,
  removal, and ordering in pathway and programme structures.
- Added `load_phase4_samples`, an idempotent command for two pathways and
  differently structured Bachelor and Diploma programmes.
- Added focused pathway/programme API, hierarchy, course reuse, ordering,
  cycle-prevention, and sample-command tests.
- Added canonical `LearningActivity` content with explicit course, lesson, or
  programme-node placements; activities can be reused without duplicating
  course content.
- Added quiz settings/questions, randomized question and option order per
  attempt, answer validation, automatic grading, protected answer keys, attempt
  history, and pass-mark results.
- Added assignment/project submissions with draft/submitted states, attempt
  history, file extension and 10 MB validation, deadlines, staff feedback, and
  manual grades.
- Added weighted assessment components and learner-specific result records.
- Added user-owned generic progress records for lessons, activities, courses,
  pathways, programme nodes, and programmes; aggregate rollups remain separate
  from reusable educational content.
- Added session login, logout, CSRF, and current-user APIs for per-learner data.
- Connected quiz, assignment/project, lesson-completion, and progress screens
  to the real REST APIs, including page-level progress cards.
- Added Phase 5 migrations, staff administration, API permissions, input
  validation, and tests for grading, ownership, file limits, activity
  availability, assessment weights, time tracking, and hierarchy rollups.
- Preserved all original Stitch exports.
- Verified the complete Django suite (31 tests), frontend suite (27 tests),
  frontend production build, Django migration drift check, and Django system
  check. Frontend lint exits successfully; existing React effect-state
  warnings remain in the course catalogue, course overview, and lesson player.

## Pending tasks

- Review and approve Phase 5 before any Phase 6 work.
- Phase 6 deployment and production configuration remain outside this
  checkpoint.
- Create activities and learner accounts through staff tools; Phase 5 does not
  create demonstration activity content or credentials.

## Known issues

- Exported HTML links point to CamelCase HTML files that do not exist in the snake_case export folders.
- The exported HTML references CDN Tailwind; the implemented application uses
  the locally installed Tailwind build.
- The HTML exports contain no application framework components or production routing.
- Interactive controls are DOM-only demonstrations.
- Several routes not included in Phase 5 (including general settings and
  resources) still use presentation-only placeholder content.
- Session authentication uses Django's default user model; account
  registration and password recovery are not included.
- Activity authoring is staff-only and currently uses Django admin and the
  documented API rather than a dedicated React authoring workflow.
- Quiz short answers use normalized exact matching; partial-credit or
  semantic grading is not implemented.
- Aggregate progress uses equal weighting for hierarchy children, while
  assessment components use their configured percentage weights.
- Uploaded submission media is served from Django's development media route;
  production file storage is deferred.
- The component sticker sheet described in the design system is missing.
- The sample database contains a web-development course but no Python course;
  therefore the Python learning pathway intentionally has no course links.
- The sample Box Model lesson has no real video URL and displays a clearly
  marked placeholder state.
- Mobile browser visual verification should be repeated after real asset and
  course data rendering.

## Next steps

1. Review the Phase 5 implementation and verification results.
2. Approve Phase 6 explicitly before deployment or production work begins.
3. Keep progress learner-owned and content canonical in all future work.

## Approval checkpoint

**Phase 5 is complete. Do not start Phase 6 until the user approves.**
