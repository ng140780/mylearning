# MyLearning

MyLearning is a personal e-learning platform for organising independent courses, goal-oriented learning pathways, and flexible academic programmes.

The application will preserve the visual direction of the exported Stitch design in `design/` and will not redesign the interface without approval.

## Technology stack

| Area | Planned technology |
|---|---|
| Frontend | React, TypeScript, Vite |
| Styling | Tailwind CSS installed locally |
| Backend | Python, Django REST Framework |
| Database | PostgreSQL |
| API communication | REST/JSON |
| Version control | Git |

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

## Phase 1 foundation setup

The React and Django foundations are created. Application domain functionality
is intentionally not implemented.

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

## Planned application URLs

The React application will be organised around routes such as:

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

## Testing

Run the available Phase 1 checks with:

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
- Django health API response behavior.
- PostgreSQL migration availability.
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

## Current status

Phase 2 design-system and application-shell implementation is complete and
awaits approval before Phase 3. Reusable placeholder routes preserve the Stitch
navigation, but no course, pathway, programme, quiz, assignment, or
learner-progress functionality has been implemented.
