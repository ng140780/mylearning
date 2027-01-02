# MyLearning Development Guide

## Development workflow

Phases 0–5 are complete, and Phase 6 integration/security work is locally
verified. This guide describes the current codebase; wait for explicit user
approval before beginning any additional phase or deployment.

Recommended workflow:

1. Read `STITCH_DESIGN_AUDIT.md` for exported UI findings.
2. Read `ARCHITECTURE.md` before choosing a frontend or backend pattern.
3. Read `DATABASE_DESIGN.md` before changing models or migrations.
4. Create or update tests before implementing behavior.
5. Implement the smallest focused backend and frontend change.
6. Run targeted tests.
7. Review the diff.
8. Create a Git checkpoint commit.
9. Update `PROJECT_PROGRESS.md` and `CHANGELOG.md`.

## Repository conventions

Keep the frontend and backend in separate directories:

```text
frontend/
backend/
design/                  # Read-only visual source
STITCH_DESIGN_AUDIT.md
ARCHITECTURE.md
DATABASE_DESIGN.md
DEVELOPMENT_GUIDE.md
PROJECT_PROGRESS.md
CHANGELOG.md
DEPLOYMENT.md
```

Do not modify files inside `design/` while adapting the interface. Treat it as source-of-truth reference material.

## Frontend conventions

- Use TypeScript for components and API data.
- Use descriptive component and prop names.
- Keep route-level components in page folders.
- Keep reusable UI components separate from API or domain logic.
- Define API response types explicitly.
- Use Tailwind local classes rather than CDN Tailwind.
- Reuse the Stitch palette and spacing instead of introducing a new visual system.

Recommended frontend folders:

```text
src/
  app/
  components/
  features/
  routes/
  services/
  styles/
  types/
```

This structure should be simplified if the first implementation reveals that it is too broad.

## Backend conventions

- Use Django apps only for meaningful domain areas.
- Keep model names singular and descriptive.
- Put validation close to domain rules.
- Use serializers for API representation and input validation.
- Keep unrelated HTTP operations in separate views or viewsets.
- Use migrations for every database schema change.
- Use environment variables for secrets and database settings.

## Naming conventions

- React components: PascalCase.
- React hooks: `use` followed by a descriptive name.
- Variables and functions: camelCase.
- Python modules and functions: snake_case.
- Django model classes: PascalCase.
- API URL names: lowercase, hyphen-free, and descriptive.
- Database join entities: descriptive relationship names.

## Comments and documentation

Comments should explain:

- Why a relationship exists.
- Why progress is stored separately from course content.
- Why a hierarchy is flexible rather than fixed.
- Non-obvious validation or aggregation logic.

Avoid comments that restate code.

Update documentation when:

- An entity or relationship changes.
- An API route changes.
- A design decision differs from the audit.
- A migration establishes a new canonical rule.

## Testing strategy

### Frontend

Test:

- Component rendering.
- Route navigation.
- Filter and search behavior.
- Video/reading lesson mode switching.
- Lesson completion UI.
- Quiz answer and result transitions.
- Responsive shell behavior.

### Backend

Test:

- Model relationships.
- Unique constraints.
- Programme hierarchy cycle validation.
- Course reuse across pathways and programmes.
- Learner/course and learner/lesson progress uniqueness.
- API permissions and validation.
- Aggregated dashboard values.

### Integration

Add integration tests for:

- Frontend API request and response behavior.
- Django REST endpoints.
- PostgreSQL migrations.

### Minimum pre-commit checks

Before a Git commit:

- Run focused tests.
- Run frontend type checking/build.
- Run Django checks/tests.
- Review migrations.
- Review UI at desktop and mobile widths.

## Git checkpoint strategy

Create small commits that represent one complete concept.

Examples:

- `chore: initialise React and Django projects`
- `feat: add reusable application shell`
- `feat: add course catalogue API`
- `feat: add lesson completion progress`

Before committing:

- Check `git status`.
- Review only intended files.
- Use descriptive commit messages.
- Do not commit secrets or environment files.
- Do not rewrite shared history without explicit approval.

Before each approved phase, inspect the current Git history and worktree. Keep
each checkpoint focused, never overwrite another contributor's changes, and
include only intended source/documentation files.

## How to understand the codebase

New contributors should read files in this order:

1. `README.md`
2. `PROJECT_PROGRESS.md`
3. `STITCH_DESIGN_AUDIT.md`
4. `ARCHITECTURE.md`
5. `DATABASE_DESIGN.md`
6. Frontend route and shell components
7. Django domain models
8. REST serializers and viewsets
9. Tests

## Accessibility requirements

Future implementation should include:

- Visible keyboard focus.
- Semantic labels for form fields.
- Accessible icon buttons.
- Keyboard-accessible navigation and accordions.
- Focus management for mobile sidebars and dialogs.
- Text alternatives for visual progress data.
- ARIA attributes only where native HTML semantics are insufficient.

## Approval boundary

Phase 0 planning and Phases 1–5 were approved and implemented. Phase 6 is
complete locally; do not begin more implementation or deploy until the user
approves the next action.

## Phase 1 startup

Frontend:

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

Backend:

```bash
cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env
.venv/bin/python manage.py migrate
.venv/bin/python manage.py runserver
```

Database setup is separate and documented in `README.md`. Environment files
must remain uncommitted.

## Phase 2 component structure

Reusable Phase 2 UI belongs in `frontend/src/components/`.

- Layout ownership belongs to `AppLayout`.
- Sidebar state belongs to `AppLayout` and is rendered by `Sidebar`.
- Top navigation composition belongs to `TopBar`.
- Route placeholders belong to `frontend/src/pages/`.
- Typed API access belongs to `frontend/src/services/`.

Before changing a component, inspect the matching Stitch export and
`mylearning_design_system.md`. Preserve existing palette, typography, spacing,
radius, and navigation patterns.

Run this verification set after component changes:

```bash
cd frontend
npm test
npm run lint
npm run format:check
npm run build
```

## Phase 3 course development

Course hierarchy changes begin with Django models and migrations. Add indexes
and unique constraints in the model so ordering and reuse rules are enforced
by PostgreSQL as well as application code.

The sample course is repeatable:

```bash
cd backend
.venv/bin/python manage.py load_sample_course
```

Running the command repeatedly updates the same slugged course and lesson
records instead of creating duplicates.

Frontend course data uses `src/types/course.ts` and
`src/services/courseService.ts`. Course pages must handle loading, API error,
and empty response states. Do not add learner completion fields to canonical
course or lesson components.

## Phase 4 pathway and programme development

The `pathways` and `programmes` apps are separate because pathway sequence and
academic qualification structure are distinct ways to reuse course content.
Never add course copies to either app; create or update the appropriate join
row instead.

Programme hierarchy changes must preserve these invariants:

- Every parent and child node belongs to the same programme.
- A node cannot be nested below itself or one of its descendants.
- Reordering covers the complete sibling set and preserves unique positions.
- The hierarchy remains configurable; do not add fixed Year/Semester/Module
  columns or assumptions.

Use the API through the React services in `frontend/src/services/`. Route
components should render loading, error, empty, and post-mutation states, and
the backend must repeat validation rather than trusting browser checks.

Load repeatable demonstration data after the sample course:

```bash
cd backend
.venv/bin/python manage.py load_sample_course
.venv/bin/python manage.py load_phase4_samples
```

Phase 4 verification:

```bash
cd backend
.venv/bin/python manage.py check
.venv/bin/python manage.py makemigrations --check --dry-run
.venv/bin/python manage.py test

cd ../frontend
npm test
npm run lint
npm run build
```

The current demonstration data has no Python course. Do not associate the web
development course with the Python pathway just to make the pathway appear
populated.

## Phase 5 activities and progress

Keep activity definitions reusable and learner records user-owned:

- Add or edit activity content through the staff-only API or Django admin.
- Place an activity on one course, lesson, or programme node through an
  `ActivityPlacement`; do not copy it to each use.
- Keep answer keys out of learner-facing serializer fields and expose
  explanations only after an attempt is submitted.
- Persist randomized quiz order on the attempt so the client and result
  review use a stable question/option order.
- Store assignment/project work as learner-owned submission attempts. Validate
  each uploaded file in Django before it is saved.
- Store learner completion in `ProgressRecord`, never on `Course`, `Lesson`,
  `LearningPathway`, or `AcademicProgramme`.
- Treat hierarchy rollups as derived data; Django computes them from canonical
  children. Assessment weights remain explicit and are not replaced with the
  equal-weight hierarchy rule.

The browser uses same-origin Django session authentication. Login first fetches
a CSRF token, then sends credentials and subsequent mutations with cookies and
the CSRF header. Login is throttled and rotates the CSRF token. Progress and
submission APIs must always filter by the signed-in learner. Staff permissions
are required for authoring and marking. Submission files use private storage;
do not expose `PRIVATE_MEDIA_ROOT` through a static server.

Run the complete Phase 5 verification set:

```bash
cd backend
.venv/bin/python manage.py test
.venv/bin/python manage.py makemigrations --check --dry-run
.venv/bin/python manage.py check

cd ../frontend
npm test
npm run lint
npm run format:check
npm run build
```

The frontend tests cover page routing, lesson completion, activity links,
staff-only controls, quiz attempt/results, assignment submission, progress
rendering, and shell interactions. Backend tests cover answer
validation/grading, ownership, deadlines and availability, private submission
downloads, public upload validation, manual grades, assessment weights,
progress rollups, session login, health checks, and sample data. Local
submission storage is private but not a durable object-storage service.

## Phase 6 security and integration workflow

Before changing permissions, session handling, or uploads, trace the complete
path from the route through view permissions and queryset filtering to the
serializer and frontend service. API privacy must not depend on frontend
controls. In particular:

- Use `PublicReadStaffWrite` for public catalogues with staff-only changes.
- Keep draft content out of public querysets and nested serializers.
- Scope progress and submissions by `request.user` on every read/write.
- Keep learner submissions outside `MEDIA_ROOT`; return protected API download
  URLs rather than direct filesystem media URLs.
- Preserve Django CSRF protection for session-authenticated mutations. Keep the
  browser API same-origin unless a separately reviewed CORS/CSRF configuration
  is required.
- Run backend migrations on a fresh test database through the normal Django
  test runner, then check migration drift.

Public learning-resource uploads are staff-managed and still publicly served
when attached to published content. The Django field validators allow only a
small extension set, check basic content signatures, and enforce 50 MB. Course
and pathway images are validated image fields with a 10 MB limit. Learner
submissions have a separate private 10 MB allowlist. Update the deployment
`client_max_body_size` and these model validators together if limits change.

Seed all existing demonstration content with:

```bash
cd backend
.venv/bin/python manage.py load_demo_data
```

The wrapper loads the sample course before pathways/programmes because those
records reference canonical courses. Its component commands are idempotent.

## Deployment preparation

Deployment is not part of local implementation verification. Review
`DEPLOYMENT.md` before configuring a server. Use
`backend/production.env.example` only as a variable-name template; generate a
unique secret, supply the real PostgreSQL URL and hostnames, and keep the live
environment file outside Git with restricted permissions. Do not enable HSTS
until HTTPS and all affected subdomains are verified.

The example deployment serves the Vite bundle through Nginx, proxies APIs and
admin to Gunicorn, exposes only public `MEDIA_ROOT`, and stores private uploads
outside the Nginx document root. Exercise migrations, backups, restore, health
probes, permissions, and logs on a non-production Linux environment before a
live release. No production host or monitoring system is configured by this
repository.

## Phase 9 AI integration workflow

- AI remains disabled unless `AI_PROVIDER` and provider-specific environment
  variables are configured. Core LMS functionality must not call or depend on
  an AI provider.
- Use `ai.providers.get_ai_adapter()` instead of provider SDK code in domain
  views. Credentials stay in Django settings and must never be serialized.
- Add provider adapters by implementing `generate(prompt, context)` and
  raising `AIProviderError` for unavailable, timed-out, rate-limited or invalid
  provider responses.
- Generation requests retrieve context with read-only course/lesson/pathway/
  programme queries. Never put credentials or private learner records in the
  provider prompt.
- Generated drafts are staff-owned review records. Preview, edit, validate,
  approve and reject actions do not publish LMS content. Import is an explicit
  staff action that creates or reuses canonical draft content.
- Assistant conversations remain learner-owned. Include source/grounding
  metadata and clearly distinguish unavailable provider responses from
  course-grounded or general-knowledge answers.

## Phase 8 authoring workflow

- Staff authoring uses the existing course, pathway, programme and activity
  domain apps. Do not add a second administration-only copy of those records.
- Every authoring mutation must still pass Django serializer/model validation
  and `IsAdminUser` or the existing staff-write permission. Frontend
  `StaffOnly` rendering is not an authorization boundary.
- Publishing actions call explicit validation before changing publication
  status. Return structured issue lists instead of replacing the data with
  generic errors.
- Section/topic/lesson reorder and move operations use explicit actions and
  database transactions to avoid transient ordering constraint failures.
- Before deleting reusable content, inspect pathway, programme, activity,
  learner-progress and submission references. Prefer draft or archived status
  when referenced content may have historical learner records.
- The React curriculum editor works with structured lesson JSON blocks. JSON
  parsing failures must remain visible to the administrator and must not
  silently overwrite saved content.

## Phase 7 personalisation workflow

- Keep `LessonNote`, `Bookmark`, and `LearningScheduleItem` in the
  user-owned `personal` Django app. Never place personal fields on canonical
  course or lesson models.
- Scope every personal viewset and export to `request.user`; generic bookmark
  and schedule targets must be validated against supported educational models.
- Global search combines public published content with authenticated personal
  notes. Never return another learner's notes.
- Resource category and tags are filter metadata on `LearningResource`; retain
  existing file-signature and URL validation.
- Dashboard and analytics endpoints read existing progress, quiz attempt,
  submission, and schedule rows. Use `data_available` or explicit unavailable
  states rather than presenting missing data as zero.
- Test learner isolation, duplicate bookmarks, note CRUD, schedule rescheduling,
  search navigation, resource filters, personal export, and analytics
  availability in both Django and React tests.

## University of London BSc hierarchy workflow

- Load the reusable BSc structure with
  `python manage.py load_uol_bsc_specialisms`.
- Keep Year 1 and Year 2 nodes as common Level 4 and Level 5 module sets.
- Keep Year 3 under a `Specialism Choice` node.
- Add each named specialism as a `Specialism` node and link only its Level 6
  module courses.
- Link the final project separately at the Year 3 level.
- Reuse existing canonical `Course` records for matching web and algorithms
  modules instead of creating duplicate course content.
- The command is repeatable and replaces the sample Bachelor node only when
  learner progress is not attached to that hierarchy.
