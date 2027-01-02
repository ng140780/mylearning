# MyLearning Project Progress

## Current phase

**Phase 9: AI-assisted learning and content generation**

Status: **Implementation and local verification complete — awaiting approval**

Phase 2 Git checkpoint: `333ba7a feat: implement Phase 2 design shell and navigation`
Phase 3 Git checkpoint: `b18e210 feat: implement Phase 3 course management and learning experience`
Phase 5 Git checkpoint: `550790c feat: implement learning activities and learner progress`

Phase 6 implementation and verification are complete. The Phase 6 Git
checkpoint is recorded in the corresponding phase commit. No production
deployment was performed. The original `design/` exports remain unchanged.

Phase 7 Git checkpoint: `feat: add personalised learning tools and analytics`

Phase 8 Git checkpoint: `feat: add content authoring and administration`

Phase 9 Git checkpoint: `5fec705 feat: add AI-assisted learning and content generation`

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

8. **Phase 7 — Advanced features and personalisation**
   - Add learner notes, bookmarks, schedules and personal data export.
   - Add global search across public and personal learning content.
   - Improve resource discovery and learner analytics.

9. **Phase 8 — Content authoring and administration**
   - Add staff-only unified administration.
   - Add course, curriculum, lesson and activity authoring.
   - Add validation, publication, archival, duplication and reuse checks.

10. **Phase 9 — AI-assisted learning and content generation**
   - Add provider-independent AI adapters.
   - Add draft generation, review and explicit import.
   - Add an optional course-aware learning assistant.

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
- Reviewed the actual Phase 1–5 code, API routes, permissions, model
  relationships, migrations, tests, and current frontend behavior rather than
  relying on earlier phase notes.
- Restricted pathway and programme changes to authenticated staff; public
  catalogue/detail responses now hide draft and archived records and draft
  nested course content.
- Kept course, section, topic, lesson, and resource APIs public-read/staff-write
  while filtering non-published content and preventing draft course/resource
  discovery through nested responses.
- Moved learner submission files to a separate private filesystem root with
  generated filenames, file-size/type/content checks, and owner-or-staff
  authenticated download responses. Public resource uploads now reject active
  HTML/SVG content and enforce an allowlist and size limit; public thumbnail
  uploads are size-limited.
- Added CSRF-protected, throttled login; explicit anonymous session status;
  CSRF token rotation; same-origin frontend requests; and development API/media
  proxies. Frontend errors retain HTTP status for authentication handling.
- Connected activity placement summaries to course, lesson, and programme
  screens; replaced the fake profile/notification data with account-backed
  profile/settings behavior and a real analytics link.
- Replaced the My Learning and Resource Library placeholders with real
  progress/resource API screens and gated pathway/programme authoring controls
  behind the staff session state.
- Added database readiness and liveness health probes and reduced progress
  summary query repetition by prefetching generic targets.
- Required production Django secret, database URL, exact allowed hosts, and
  explicit trusted origins; enabled secure cookie/HTTPS defaults, rejected
  wildcard hosts/origins, added connection health checks and console logging,
  and kept HSTS opt-in pending host verification.
- Added Gunicorn, a production environment template, Linux/Nginx/systemd
  examples, a deployment checklist, health monitoring guidance, and
  PostgreSQL/public/private-media backup and restore instructions.
- Added migrations for private submission storage, generic resource object IDs,
  safe public-resource validators, and public thumbnail size validators.
- Added the idempotent `load_demo_data` wrapper, preserving the existing course,
  pathway, and programme seed commands.
- Added regression/security tests for anonymous/staff permissions, hidden
  drafts, login CSRF/session status, private file ownership and serving, safe
  uploads, health readiness, progress target links, and repeatable seed data.
- Live integration testing found the local development database had unapplied
  Phase 5 migrations; applying the checked-in migrations restored the course
  API without discarding data.
- Avoided unnecessary anonymous progress-summary requests by checking the
  current session before requesting private learner data; added a regression
  assertion for this behavior.
- Verified the frontend and API health endpoints, catalogue-to-course-to-lesson
  navigation, mobile slide-over navigation, and horizontal overflow at 390px
  mobile and 1366px desktop widths.
- Final validation: all 42 backend tests and 28 frontend tests pass; the
  frontend TypeScript production build, Django migration/system checks,
  production security check, and Gunicorn configuration check pass.
- Frontend lint exits successfully with the same three existing
  `react(set-state-in-effect)` warnings in course catalogue, overview, and
  lesson player. No browser console errors or failing API responses remained
  in the final live route checks.
- Added the `personal` Django app with learner-owned lesson notes, generic
  content bookmarks, and reschedulable learning schedule items.
- Added personal dashboard, global search, notes, bookmark library, learning
  planner, and learner analytics React screens; lesson and course pages now
  expose bookmark actions and lesson pages can save lesson notes.
- Added resource category/tag filtering and personal resource bookmarks.
- Added JSON personal-data export and endpoint-backed analytics derived from
  stored progress, quiz attempts and submissions.
- Added 6 focused Phase 7 backend tests. Full backend suite passes 48 tests
  and frontend suite passes 31 tests.
- Frontend TypeScript production build passes; lint exits successfully with
  existing effect warnings plus one new searchable-effect warning.
- Added staff-only authoring APIs and React administration screens for courses,
  curriculum, lessons and activities.
- Added publish/archive/duplicate and content validation actions for reusable
  courses and learning activities.
- Added curriculum section/topic/lesson CRUD and reorder/move operations.
- Added reuse-reference reporting and deletion protection for referenced
  courses, lessons and activities.
- Full Phase 8 validation: 52 Django tests and 31 frontend tests pass.
- Frontend production build passes and Django migration/system checks pass.
- Browser smoke checks render the staff administration route with permission
  gating and no guest route errors or horizontal overflow.
- Added the optional `ai` app with disabled, mock and OpenAI-compatible
  provider adapters. Credentials remain environment-only.
- Added staff generation requests, prompt templates, draft preview/edit,
  approval/rejection and explicit import workflows.
- Added learner-owned AI conversations with lesson/course grounding metadata
  and safe unavailable-provider responses.
- Full Phase 9 validation: 57 Django tests and 32 frontend tests pass.
- Added the University of London BSc Computer Science Year 1–3 hierarchy,
  seven Year 3 specialisms and the CM3070 final project. Module courses are
  linked through canonical join rows and existing web/algorithms courses are
  reused where available.
- Verified the UoL hierarchy in the public programme API and browser: 63
  programme nodes, seven specialisms and 52 course links.
- Final backend suite: 61 tests pass. Frontend suite: 32 tests pass.
- Browser validation of the live app found and fixed direct lesson retrieval
  after the authoring serializer change; lesson pages now retain course,
  previous/next, resource and activity navigation fields.
- Browser validation found and fixed display-order collisions when adding
  course sections, topics or lessons. New records now append after the highest
  existing position.
- Browser validation found and fixed activity creation by importing `Decimal`
  in the activity serializer.
- Desktop and mobile smoke routes passed for learner, assistant, resources,
  notes, planner, search, analytics and administration areas. No page errors,
  failed API responses or horizontal overflow remained in the final route pass.
- Automated browser-test records for notes, bookmarks, schedules, progress,
  conversations, sections and activities were removed after verification.
- Final backend suite: 60 tests pass with `--keepdb`; frontend suite: 32 tests
  pass and the production build passes.

## Pending tasks

- Review Phase 9 and approve any future work explicitly.
- Production still requires real secret management, PostgreSQL, DNS/TLS,
  service permissions, backups/restore drills, monitoring, and an operator
  review of the deployment examples.
- Create staff/learner accounts through controlled administrative procedures;
  demo data does not create activities, users, or credentials.

## Known issues

- Exported HTML links point to CamelCase HTML files that do not exist in the snake_case export folders.
- The exported HTML references CDN Tailwind; the implemented application uses
  the locally installed Tailwind build.
- The HTML exports contain no application framework components or production routing.
- Interactive controls are DOM-only demonstrations.
- Account registration, password reset/recovery, and staff invitation are not
  implemented; accounts must be created administratively.
- Session authentication uses Django's default user model; account
  registration and password recovery are not included.
- Activity authoring is staff-only and currently uses Django admin and the
  documented API rather than a dedicated React authoring workflow.
- Quiz short answers use normalized exact matching; partial-credit or
  semantic grading is not implemented.
- Aggregate progress uses equal weighting for hierarchy children, while
  assessment components use their configured percentage weights.
- Uploaded submission files use local private filesystem storage; durable
  object storage, malware scanning, backup automation, and restore monitoring
  are not configured.
- The public resource and thumbnail upload rules are enforced in Django, but
  uploaded public course assets still live on local disk and need host-specific
  retention/backup controls.
- Deployment examples have not been tested on a real Linux host or against a
  real TLS endpoint. HSTS is intentionally disabled by default.
- Database readiness and application liveness endpoints exist, but no external
  monitoring/alerting service is configured.
- The component sticker sheet described in the design system is missing.
- The sample database contains a web-development course but no Python course;
  therefore the Python learning pathway intentionally has no course links.
- The sample Box Model lesson has no real video URL and displays a clearly
  marked placeholder state.
- Browser verification covered the sample course at mobile and desktop widths;
  not every route or every intermediate tablet breakpoint received a manual
  visual comparison against PNG previews.
- Phase 7 analytics are derived from existing stored progress and activity
  records. Missing values are explicitly identified as unavailable; no zero
  score or completion is invented for missing quiz/submission data.
- Phase 7 notes, bookmarks and schedule items use session authentication and
  are isolated by Django learner ownership. No shared-family or group
  personalisation behavior is included.
- Global search currently performs database ILIKE-style text queries and is
  not backed by a search engine or relevance ranking index.
- AI defaults to disabled. No live hosted provider was tested; the
  OpenAI-compatible adapter only implements chat/completions JSON responses.
  Generated content is draft-only until staff approval and explicit import.

## Next steps

1. Review the Phase 9 implementation, tests, and AI limitations.
2. Wait for explicit approval before starting another development phase.
3. If deployment is separately approved, validate the documented procedure on
   a non-production Linux environment before any live release.

## Approval checkpoint

**Phase 9 is locally complete. Do not start another implementation phase or
deploy the application until the user approves.**

## Local single-user convenience

When `DEBUG=true`, Django automatically creates and logs in a staff/superuser
account named `mylearning-owner`. This avoids repeated login during local
development while preserving the existing multi-user Django session model.
Set `AUTO_LOGIN=false` or use `DEBUG=false` to disable it. Production must
never enable automatic login.

Validation:

- Focused auto-login test passed.
- Full backend suite passes 58 tests.
- Frontend suite passes 32 tests.
- Frontend production build passes.
