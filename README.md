# MyLearning

MyLearning is a personal e-learning platform for organising reusable courses,
goal-oriented learning pathways, flexible academic programmes, and learner-owned
progress.

The React application follows the approved Google Stitch visual reference in
`design/`. The exports remain unchanged.

## Technology stack

| Area              | Technology                     |
| ----------------- | ------------------------------ |
| Frontend          | React, TypeScript, Vite        |
| Styling           | Tailwind CSS installed locally |
| Backend           | Python, Django REST Framework  |
| Database          | PostgreSQL                     |
| API communication | REST/JSON                      |
| Version control   | Git                            |

## Core concepts

- **Course:** reusable content containing sections, topics, lessons, media, resources, quizzes, assignments, projects, and assessments.
- **Learning pathway:** a goal-oriented sequence or collection of reusable courses.
- **Academic programme:** a qualification with a flexible hierarchy, such as a bachelor, master, diploma, or custom qualification.

Courses are linked to pathways and programmes rather than copied. Progress belongs to a learner and a reusable course, with programme or pathway context added separately where required.

## Project structure

Project and design documentation lives at the project root:

- `STITCH_DESIGN_AUDIT.md`
- `ARCHITECTURE.md`
- `DATABASE_DESIGN.md`
- `DEVELOPMENT_GUIDE.md`
- `PROJECT_PROGRESS.md`
- `CHANGELOG.md`
- `DEPLOYMENT.md`

The `design/` directory is the read-only visual source for implementation. It contains 14 HTML screen exports, PNG previews, and local PNG assets.

## Running the application

For local development, MyLearning automatically creates and logs in a staff
owner account named `mylearning-owner`. This convenience is enabled only when
`DEBUG=true`; production settings keep normal authentication. It is temporary
single-user behavior and will be replaced by account selection in a future
multi-user phase.

Start PostgreSQL and configure local environment files before launching the
frontend and backend development servers.

```bash
# Frontend
cd frontend
npm ci
npm run dev

# Backend
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Start PostgreSQL separately. Local database credentials are supplied through
`backend/.env` and must never be committed. The example database credentials
are development-only.

Copy the environment examples before running locally:

```bash
cp frontend/.env.example frontend/.env.local
cp backend/.env.example backend/.env
```

Create the PostgreSQL database and role from your local PostgreSQL administrator
account before starting Django. The example role and database are:

```text
Database: mylearning
User: mylearning
Password: mylearning_dev_password
Host: 127.0.0.1
Port: 5432
```

Never reuse the example password or development secret for a shared or
production environment. See [DEPLOYMENT.md](./DEPLOYMENT.md) for production
configuration requirements.

## Application URLs

The React application currently exposes routes such as:

- `/dashboard`
- `/learning`
- `/courses`
- `/courses/:courseId`
- `/pathways`
- `/pathways/:pathwayId`
- `/programmes`
- `/programmes/:programmeId`
- `/programmes/:programmeId/editor`
- `/resources`
- `/analytics`
- `/settings`
- `/notes`
- `/planner`
- `/search`
- `/admin`
- `/admin/courses`
- `/admin/courses/:courseSlug`
- `/admin/activities`
- `/lessons/:lessonId`
- `/quizzes/:quizId`
- `/assignments/:assignmentId`

Course, lesson, pathway, programme, quiz, assignment/project, assessment,
resource, account, and progress screens use the available APIs. Private
progress and submissions require sign-in; pathway and programme authoring
requires a staff account.

## Testing

Run the frontend and backend checks with:

```bash
cd frontend
npm test
npm run lint
npm run build

cd ../backend
.venv/bin/python manage.py test
.venv/bin/python manage.py check
```

The test suite currently covers:

- React component and interaction tests.
- Phase 2 routes and application-shell interactions.
- Phase 3 catalogue, overview and lesson API integration tests.
- Quiz question privacy, automatic grading, learner-scoped submissions,
  assessment weights, and progress rollups.
- Django health API response behavior.
- PostgreSQL schema migration availability.
- Private file-download ownership and upload validation.
- Frontend production build and lint validation.

The Phase 6 validation baseline was 42 backend tests and 28 frontend tests.
The frontend lint command exits successfully with three existing
`react(set-state-in-effect)` warnings in course catalogue, overview, and lesson
player data-loading effects.

Live browser checks also verified the course catalogue, course overview, and
lesson navigation at 390px mobile and 1366px desktop widths. The sample course
rendered successfully after applying pending local development migrations.

## Phase 3 course API

The course foundation exposes:

- `GET /api/courses/`
- `GET /api/courses/{slug}/`
- `GET /api/courses/sections/{id}/`
- `GET /api/courses/topics/{id}/`
- `GET /api/courses/lessons/{id}/`
- `GET /api/courses/resources/{id}/`
- `GET /api/courses/resources/`

Catalogue search and filters use `search`, `difficulty`,
`publication_status`, `ordering`, and `page` query parameters.

Load the repeatable demonstration course:

```bash
cd backend
.venv/bin/python manage.py load_sample_course
```

## Phase 4 pathway and programme APIs

Learning pathways refer to existing course records through an ordered join
entity. Optional stages group pathway courses without changing canonical
course content. Academic programmes use configurable, unlimited-depth
parent-child nodes; each node can reference reusable courses.

Key endpoints include:

- `GET|POST /api/pathways/`
- `GET|PATCH|DELETE /api/pathways/{slug}/`
- `GET|POST /api/pathways/{slug}/courses/`
- `POST /api/pathways/{slug}/reorder-courses/`
- `POST /api/pathways/{slug}/reorder-stages/`
- `GET|POST /api/programmes/`
- `GET|PATCH|DELETE /api/programmes/{slug}/`
- `GET|POST|PATCH|DELETE /api/programmes/nodes/`
- `POST /api/programmes/{slug}/reorder-nodes/`
- `GET|POST /api/programmes/nodes/{id}/courses/`
- `POST /api/programmes/nodes/{id}/reorder-courses/`

List endpoints support DRF pagination, search, ordering, and domain filters.
Archived records are omitted from the default catalogues, but can still be
retrieved by slug and restored.

Load repeatable pathway and programme examples after the course sample has
been loaded:

```bash
cd backend
.venv/bin/python manage.py load_phase4_samples
```

The command does not create courses. If a Python course is not available, the
Python pathway remains unlinked rather than reusing unrelated web-development
content.

Load the course, pathway, and programme sample data together (idempotently):

```bash
cd backend
.venv/bin/python manage.py load_demo_data
```

## Phase 5 learning activities and progress

Learning activities are canonical records, separate from course, lesson, and
programme content. `ActivityPlacement` links one activity to one course,
lesson, or programme node; quizzes, assignments, and projects can be reused
without copying activity content. Assessments combine existing activities
through weighted `AssessmentComponent` relationships.

Learner records are owned by the signed-in Django user. `ProgressRecord`
tracks an individual lesson, activity, course, pathway, programme node, or
programme. Lesson completion and activity results update hierarchical
rollups; children in a hierarchy contribute equally, while assessment
components use their configured percentage weights. Summary time includes
lesson and non-assessment activity time so aggregate assessment records are
not counted a second time.

Key Phase 5 API routes:

- `GET|POST /api/activities/` and `GET|PATCH|DELETE
/api/activities/{slug}/` (staff-only authoring; published activities are
  readable).
- `GET /api/activities/quizzes/{slug}/`,
  `GET /api/activities/quizzes/{slug}/attempts/`,
  `POST /api/activities/quizzes/{slug}/start_attempt/`, and
  `POST /api/activities/quiz-attempts/{id}/submit/`.
- `GET /api/activities/assignments/{slug}/` and
  `GET|POST /api/activities/assignments/{slug}/submissions/`.
- `GET /api/activities/assessments/` and
  `POST /api/activities/assessments/{id}/components/`.
- `PATCH|DELETE /api/activities/assessment-components/{id}/` for staff
  component management.
- `PATCH /api/activities/submission/{id}/grade/` (staff only).
- `GET /api/progress/`, `GET /api/progress/summary/`, and
  `POST /api/progress/lessons/{id}/`.
- `GET /api/auth/csrf/`, `POST /api/auth/login/`,
  `POST /api/auth/logout/`, and `GET /api/auth/me/`.

The browser uses Django session authentication, cookies, and CSRF tokens.
Create a local account with
`cd backend && .venv/bin/python manage.py createsuperuser`, then sign in at
`/login`. Staff accounts can manage activities through Django admin and the
staff-only API. No sample activity content or learner credentials are included. Learner
submission uploads are private, validated, and limited to 10 MB per file.
Public resource uploads are allowlisted and limited to 50 MB; course/pathway
images are limited to 10 MB.

Run the complete project validation with:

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

## Phase 7 personalisation

Phase 7 adds learner-owned notes, bookmarks and learning schedules. Notes are
created from lesson screens and can be searched and edited in `/notes`.
Schedules support target dates, rescheduling, overdue filtering and completion
status in `/planner`. `/search` combines public learning content with the
signed-in learner's notes. `/dashboard` and `/analytics` derive personal
summaries from stored progress and activity records.

The personal API includes:

- `GET|POST|PATCH|DELETE /api/personal/notes/`
- `GET|POST|DELETE /api/personal/bookmarks/`
- `GET|POST|PATCH|DELETE /api/personal/schedule/`
- `GET /api/personal/search/?q=...&type=...`
- `GET /api/personal/dashboard/`
- `GET /api/personal/analytics/`
- `GET /api/personal/export/`

Learning resources support `category` and `tag` query filters. The export
downloads JSON containing only the signed-in learner's personal records and
progress references.

The Phase 7 test baseline is 48 backend tests and 31 frontend tests. Frontend
lint exits successfully with React effect-state warnings.

## Phase 8 content authoring

Staff users can open `/admin` for the content administration dashboard,
`/admin/courses` for course management and
`/admin/courses/:courseSlug` for curriculum editing. `/admin/activities`
provides activity creation, publication, archival and duplication controls.

Staff course and activity authoring uses:

- `POST|PATCH|DELETE /api/courses/{slug}/`
- `POST /api/courses/{slug}/publish|archive|duplicate/`
- `GET /api/courses/{slug}/validate_content|references/`
- `POST|PATCH|DELETE /api/courses/sections|topics|lessons/`
- `POST /api/courses/sections/reorder/`
- `POST /api/courses/topics/reorder/`
- `POST /api/courses/lessons/reorder/`
- `POST /api/activities/{slug}/publish|archive|duplicate/`
- `GET /api/activities/{slug}/validate_content|references/`
- `GET /api/authoring/dashboard/`

The full Phase 8 validation baseline is 52 backend tests and 31 frontend
tests. The frontend lint command succeeds with React effect-state warnings.

## Phase 9 AI-assisted learning

AI is optional and disabled by default. Supported provider values are:

- `disabled`: no provider connection.
- `mock`: deterministic non-network responses for tests and demonstrations.
- `openai-compatible`: POST `/chat/completions` to a compatible local or hosted API.

Configure only through Django environment variables:

```text
AI_PROVIDER=disabled
AI_API_BASE_URL=
AI_API_KEY=
AI_MODEL=
AI_REQUEST_TIMEOUT_SECONDS=30
```

Staff routes and APIs provide prompt templates, draft generation, preview,
editing, approval/rejection and explicit import. Learners can use
`/assistant`; conversations remain learner-owned and course context is
identified as grounded or general knowledge.

Key API groups:

- `GET|POST|PATCH|DELETE /api/ai/templates/`
- `GET|POST /api/ai/requests/`
- `POST /api/ai/requests/generate/`
- `GET|PATCH|POST /api/ai/drafts/`
- `POST /api/ai/drafts/{id}/preview|approve|reject|import_content/`
- `GET|POST /api/ai/conversations/`
- `POST /api/ai/conversations/{id}/message/`

The provider status endpoint reports configuration presence but never returns
the API key.

Final browser and automated validation includes 61 backend tests and 32
frontend tests. Desktop and mobile routes were checked in-browser with no
remaining route overflow or console/page-error failures.

## University of London BSc hierarchy

The repeatable `load_uol_bsc_specialisms` command builds the
`bachelor-computer-science` programme with:

- Year 1: Level 4 common modules.
- Year 2: Level 5 common modules.
- Year 3: a configurable specialism choice.
- Final Project: `CM3070`.

The specialism choices are:

- Web and Mobile Development
- Virtual Reality
- Games Development
- Physical Computing and the Internet of Things
- Data Science
- Machine Learning and Artificial Intelligence
- User Experience

The command loads module metadata and REPL resource links from
[`world-class/REPL`](https://github.com/world-class/REPL). It reuses existing
canonical courses when available, including web development and Algorithms,
Part I, and never duplicates those course records.

Run it with:

```bash
cd backend
.venv/bin/python manage.py load_uol_bsc_specialisms
```

## Current status

**Phase 9 — AI-assisted learning and content generation: implementation and
local validation complete; awaiting approval before any further phase.**

No production deployment has been performed. Review
[DEPLOYMENT.md](./DEPLOYMENT.md) and its checklist; host-specific TLS, database,
backup, permissions, and monitoring must still be verified before production
use. The original `design/` exports remain unchanged.
