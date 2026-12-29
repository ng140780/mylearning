# MyLearning

MyLearning is a personal e-learning platform for organising independent courses, goal-oriented learning pathways, and flexible academic programmes.

The application will preserve the visual direction of the exported Stitch design in `design/` and will not redesign the interface without approval.

## Technology stack

| Area              | Planned technology             |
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

Phase 0 has produced planning documents at the project root:

- `STITCH_DESIGN_AUDIT.md`
- `ARCHITECTURE.md`
- `DATABASE_DESIGN.md`
- `DEVELOPMENT_GUIDE.md`
- `PROJECT_PROGRESS.md`
- `CHANGELOG.md`

The `design/` directory is the read-only visual source for implementation. It contains 14 HTML screen exports, PNG previews, and local PNG assets.

## Running the application

The frontend and backend foundations are implemented. Start PostgreSQL and
configure the environment files before launching the two application servers.

```bash
# Frontend
cd frontend
npm install
npm run dev

# Backend
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Start PostgreSQL separately. PostgreSQL 18 is the foundation database used by
the backend. Local database credentials are supplied through
`backend/.env` and must never be committed. Use `backend/.env.example` as a
template.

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

Change these values for a shared or production environment.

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
- `/lessons/:lessonId`
- `/quizzes/:quizId`
- `/assignments/:assignmentId`

Quiz, assignment/project, assessment-results, lesson-progress, and analytics
screens are connected to the Phase 5 APIs. General settings and resources
remain presentation placeholders.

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
- Frontend build and lint validation.

## Phase 3 course API

The course foundation exposes:

- `GET /api/courses/`
- `GET /api/courses/{slug}/`
- `GET /api/courses/sections/{id}/`
- `GET /api/courses/topics/{id}/`
- `GET /api/courses/lessons/{id}/`
- `GET /api/courses/resources/{id}/`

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
staff-only API. This phase creates no sample activity content or sample user
credentials. Submission uploads allow configured document, source, archive,
and image extensions up to 10 MB per file.

Run Phase 5 validation with:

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

## Current status

**Phase 5 — Learning activities and learner progress: implemented; awaiting
approval before Phase 6.**

Completed screens include the quiz and results interface, assignment/project
submission and feedback, weighted assessment results, lesson completion,
course/pathway/programme progress, and progress analytics dashboard. Existing
course, pathway, programme, and Stitch design exports remain intact.
