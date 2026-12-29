# MyLearning Project Progress

## Current phase

**Phase 4: Learning pathways and academic programmes**

Status: **Implementation complete — awaiting approval before Phase 5**

Phase 2 Git checkpoint: `333ba7a feat: implement Phase 2 design shell and navigation`
Phase 3 Git checkpoint: `b18e210 feat: implement Phase 3 course management and learning experience`

Phase 4 implementation and verification are complete. The requested Git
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

## Pending tasks

- Review and approve Phase 4 before any Phase 5 implementation.
- Phase 5: implement quizzes, assignments, projects, assessments, and learner
  progress tracking only after approval.
- Authentication and multi-user permissions remain future architecture work.

## Known issues

- Exported HTML links point to CamelCase HTML files that do not exist in the snake_case export folders.
- Tailwind is loaded through a CDN rather than a local build.
- The HTML exports contain no application framework components or production routing.
- Interactive controls are DOM-only demonstrations.
- Search, lesson completion, quiz answers, notes, and hierarchy edits do not persist.
- The stitch export has no authentication or API integration.
- The component sticker sheet described in the design system is missing.
- The sample database contains a web-development course but no Python course;
  therefore the Python learning pathway intentionally has no course links.
- Quiz, assignment, project, assessment, and full progress tracking remain
  outside Phase 4.
- The sample Box Model lesson has no real video URL and displays a clearly
  marked placeholder state.
- Mobile browser visual verification should be repeated after real asset and
  course data rendering.

## Next steps

1. Review the Phase 4 implementation and verification results.
2. Approve Phase 5 before any further application functionality is started.
3. Keep course content canonical and reusable in all later domains.

## Approval checkpoint

**Phase 4 is complete. Do not start Phase 5 until the user approves.**
