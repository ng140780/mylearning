from decimal import Decimal
from datetime import timedelta
from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError as DjangoValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from courses.models import Course, CourseSection, CourseTopic, Lesson
from pathways.models import LearningPathway, PathwayCourse
from programmes.models import AcademicProgramme, ProgrammeNode, ProgrammeNodeCourse

from .models import (
    ActivityPlacement,
    ActivitySubmission,
    Assessment,
    AssessmentComponent,
    LearningActivity,
    ProgressRecord,
    QuizAnswer,
    QuizAttempt,
    QuizConfiguration,
    QuizQuestion,
    SubmissionFile,
)
from .progress import get_progress, refresh_all_progress, set_progress


User = get_user_model()


class LearningActivityApiTests(TestCase):
    def setUp(self):
        self.learner = User.objects.create_user(
            username="learner-one", password="safe-test-password"
        )
        self.other_learner = User.objects.create_user(
            username="learner-two", password="safe-test-password"
        )
        self.staff = User.objects.create_user(
            username="teacher",
            password="safe-test-password",
            is_staff=True,
        )
        self.client = APIClient()
        self.course = Course.objects.create(
            title="Web Development",
            slug="web-development",
            description="Course description.",
            short_description="Course summary.",
            estimated_duration=90,
            publication_status=Course.PublicationStatus.PUBLISHED,
        )
        self.section = CourseSection.objects.create(
            course=self.course, title="CSS", display_order=0
        )
        self.topic = CourseTopic.objects.create(
            section=self.section, title="Layout", display_order=0
        )
        self.lesson = Lesson.objects.create(
            topic=self.topic,
            title="Flexbox",
            slug="flexbox",
            lesson_type=Lesson.LessonType.TEXT,
            publication_status=Lesson.PublicationStatus.PUBLISHED,
            display_order=0,
        )
        self.quiz_activity = LearningActivity.objects.create(
            title="CSS Quiz",
            slug="css-quiz",
            activity_type=LearningActivity.ActivityType.QUIZ,
            publication_status=LearningActivity.PublicationStatus.PUBLISHED,
            maximum_marks=Decimal("4"),
            completion_requirements={"must_pass": True},
        )
        self.quiz = QuizConfiguration.objects.create(
            activity=self.quiz_activity,
            pass_mark=Decimal("3"),
            randomize_question_order=True,
        )
        ActivityPlacement.objects.create(
            activity=self.quiz_activity,
            lesson=self.lesson,
            display_order=0,
            required=True,
        )
        self.choice = QuizQuestion.objects.create(
            quiz=self.quiz,
            prompt="Which layout property?",
            question_type=QuizQuestion.QuestionType.MULTIPLE_CHOICE,
            answer_options=[
                {"id": "flex", "text": "display: flex"},
                {"id": "grid", "text": "display: grid"},
            ],
            correct_answer=["flex"],
            marks=Decimal("2"),
            display_order=0,
        )
        self.true_false = QuizQuestion.objects.create(
            quiz=self.quiz,
            prompt="Flexbox has a main axis.",
            question_type=QuizQuestion.QuestionType.TRUE_FALSE,
            correct_answer=True,
            marks=Decimal("1"),
            display_order=1,
        )
        self.short_answer = QuizQuestion.objects.create(
            quiz=self.quiz,
            prompt="Property for space between flex items?",
            question_type=QuizQuestion.QuestionType.SHORT_ANSWER,
            correct_answer=["gap", "column-gap"],
            marks=Decimal("1"),
            display_order=2,
        )

    def test_quiz_detail_hides_answers_and_attempt_api_grades_supported_types(self):
        response = self.client.get("/api/activities/quizzes/css-quiz/")
        self.assertEqual(response.status_code, 200)
        question_data = response.data["quiz"]["questions"][0]
        self.assertNotIn("correct_answer", question_data)
        self.assertNotIn("explanation", question_data)

        unauthenticated = self.client.post(
            "/api/activities/quizzes/css-quiz/start_attempt/", {}, format="json"
        )
        self.assertEqual(unauthenticated.status_code, 403)

        self.client.force_authenticate(self.learner)
        started = self.client.post(
            "/api/activities/quizzes/css-quiz/start_attempt/", {}, format="json"
        )
        self.assertEqual(started.status_code, 201)
        self.assertEqual(set(started.data["question_order"]), {
            self.choice.pk,
            self.true_false.pk,
            self.short_answer.pk,
        })

        submitted = self.client.post(
            f"/api/activities/quiz-attempts/{started.data['id']}/submit/",
            {
                "answers": [
                    {"question_id": self.choice.pk, "response": ["flex"]},
                    {"question_id": self.true_false.pk, "response": True},
                    {"question_id": self.short_answer.pk, "response": "  GAP  "},
                ],
                "time_spent_seconds": 83,
            },
            format="json",
        )
        self.assertEqual(submitted.status_code, 200)
        self.assertEqual(Decimal(submitted.data["score"]), Decimal("4"))
        self.assertTrue(submitted.data["passed"])
        self.assertEqual(submitted.data["time_spent_seconds"], 83)
        self.assertEqual(QuizAnswer.objects.filter(attempt_id=started.data["id"]).count(), 3)
        self.assertEqual(
            get_progress(self.learner, self.quiz_activity).completion_percent,
            Decimal("100"),
        )
        self.assertEqual(
            get_progress(self.other_learner, self.quiz_activity).status,
            ProgressRecord.Status.NOT_STARTED,
        )

    def test_quiz_rejects_malformed_answers_and_enforces_attempt_limit(self):
        self.quiz_activity.maximum_attempts = 1
        self.quiz_activity.save(update_fields=["maximum_attempts"])
        self.client.force_authenticate(self.learner)
        started = self.client.post(
            "/api/activities/quizzes/css-quiz/start_attempt/", {}, format="json"
        )
        invalid = self.client.post(
            f"/api/activities/quiz-attempts/{started.data['id']}/submit/",
            {
                "answers": [
                    {"question_id": self.choice.pk, "response": ["not-an-option"]}
                ]
            },
            format="json",
        )
        self.assertEqual(invalid.status_code, 400)
        self.assertFalse(
            QuizAttempt.objects.get(pk=started.data["id"]).answers.exists()
        )
        partial = self.client.post(
            f"/api/activities/quiz-attempts/{started.data['id']}/submit/",
            {"answers": []},
            format="json",
        )
        self.assertEqual(partial.status_code, 200)
        self.assertEqual(Decimal(partial.data["score"]), Decimal("0"))
        self.assertEqual(len(partial.data["answers"]), 3)
        denied = self.client.post(
            "/api/activities/quizzes/css-quiz/start_attempt/", {}, format="json"
        )
        self.assertEqual(denied.status_code, 400)

    def test_future_and_unpublished_activities_are_not_publicly_available(self):
        future = LearningActivity.objects.create(
            title="Future quiz",
            slug="future-quiz",
            activity_type=LearningActivity.ActivityType.QUIZ,
            publication_status=LearningActivity.PublicationStatus.PUBLISHED,
            available_from=timezone.now() + timedelta(days=1),
        )
        QuizConfiguration.objects.create(activity=future)
        draft = LearningActivity.objects.create(
            title="Draft quiz",
            slug="draft-quiz",
            activity_type=LearningActivity.ActivityType.QUIZ,
            publication_status=LearningActivity.PublicationStatus.DRAFT,
        )
        QuizConfiguration.objects.create(activity=draft)

        self.assertEqual(
            self.client.get("/api/activities/quizzes/future-quiz/").status_code,
            404,
        )
        self.assertEqual(
            self.client.get("/api/activities/quizzes/draft-quiz/").status_code,
            404,
        )

    def test_question_validation_rejects_invalid_correct_answers(self):
        question = QuizQuestion(
            quiz=self.quiz,
            prompt="Pick an option.",
            question_type=QuizQuestion.QuestionType.MULTIPLE_CHOICE,
            answer_options=[{"id": "a", "text": "A"}, {"id": "b", "text": "B"}],
            correct_answer=["missing"],
            marks=1,
        )
        with self.assertRaises(DjangoValidationError):
            question.full_clean()

        true_false = QuizQuestion(
            quiz=self.quiz,
            prompt="Boolean?",
            question_type=QuizQuestion.QuestionType.TRUE_FALSE,
            correct_answer="true",
            marks=1,
        )
        with self.assertRaises(DjangoValidationError):
            true_false.full_clean()

    def test_activity_authoring_is_staff_only_and_invalid_placement_rejected(self):
        data = {
            "title": "New exercise",
            "activity_type": "assignment",
            "publication_status": "published",
            "placements": [{"course": self.course.pk, "lesson": self.lesson.pk}],
        }
        denied = self.client.post(
            "/api/activities/", data, format="json"
        )
        self.assertEqual(denied.status_code, 403)
        self.client.force_authenticate(self.staff)
        invalid = self.client.post("/api/activities/", data, format="json")
        self.assertEqual(invalid.status_code, 400)

    def test_staff_question_authoring_assigns_and_validates_order(self):
        self.client.force_authenticate(self.staff)
        question_data = {
            "prompt": "What property changes text color?",
            "question_type": "multiple_choice",
            "answer_options": [
                {"id": "color", "text": "color"},
                {"id": "font", "text": "font"},
            ],
            "correct_answer": ["color"],
            "marks": "1",
        }
        created = self.client.post(
            "/api/activities/css-quiz/questions/",
            question_data,
            format="json",
        )
        self.assertEqual(created.status_code, 201)
        self.assertEqual(created.data["display_order"], 3)

        duplicate = self.client.post(
            "/api/activities/css-quiz/questions/",
            {**question_data, "display_order": 3},
            format="json",
        )
        self.assertEqual(duplicate.status_code, 400)

    def test_assignment_submission_history_manual_grade_and_learner_isolation(self):
        assignment = LearningActivity.objects.create(
            title="Portfolio project",
            slug="portfolio-project",
            activity_type=LearningActivity.ActivityType.PROJECT,
            publication_status=LearningActivity.PublicationStatus.PUBLISHED,
            maximum_marks=Decimal("10"),
            completion_requirements={
                "requires_grade": True,
                "must_pass": True,
                "pass_mark": 7,
            },
        )
        ActivityPlacement.objects.create(
            activity=assignment, course=self.course, display_order=1
        )
        self.client.force_authenticate(self.learner)
        submitted = self.client.post(
            "/api/activities/assignments/portfolio-project/submissions/",
            {"submission_text": "My project source", "status": "submitted"},
            format="multipart",
        )
        self.assertEqual(submitted.status_code, 201)
        self.assertEqual(submitted.data["attempt_number"], 1)
        self.assertEqual(
            self.client.get(
                "/api/activities/assignments/portfolio-project/submissions/"
            ).data[0]["status"],
            "submitted",
        )

        self.client.force_authenticate(self.other_learner)
        self.assertEqual(
            self.client.get(
                "/api/activities/assignments/portfolio-project/submissions/"
            ).data,
            [],
        )
        self.client.force_authenticate(self.staff)
        graded = self.client.patch(
            f"/api/activities/submission/{submitted.data['id']}/grade/",
            {"score": "8", "feedback": "Good work."},
            format="json",
        )
        self.assertEqual(graded.status_code, 200)
        self.assertEqual(graded.data["status"], "graded")
        self.assertEqual(graded.data["feedback"], "Good work.")

        self.client.force_authenticate(self.learner)
        retry = self.client.post(
            "/api/activities/assignments/portfolio-project/submissions/",
            {"submission_text": "Improved work", "status": "submitted"},
            format="multipart",
        )
        self.assertEqual(retry.status_code, 201)
        self.assertEqual(retry.data["attempt_number"], 2)

    def test_submission_files_validate_extension_and_size(self):
        assignment = LearningActivity.objects.create(
            title="File upload assignment",
            slug="file-upload-assignment",
            activity_type=LearningActivity.ActivityType.ASSIGNMENT,
            publication_status=LearningActivity.PublicationStatus.PUBLISHED,
        )
        submission = ActivitySubmission.objects.create(
            learner=self.learner,
            activity=assignment,
            attempt_number=1,
        )
        invalid_extension = SubmissionFile(
            submission=submission,
            file=SimpleUploadedFile("script.exe", b"no"),
            original_name="script.exe",
        )
        with self.assertRaises(DjangoValidationError):
            invalid_extension.full_clean()

        oversized = SubmissionFile(
            submission=submission,
            file=SimpleUploadedFile("large.zip", b"x" * (10 * 1024 * 1024 + 1)),
            original_name="large.zip",
        )
        with self.assertRaises(DjangoValidationError):
            oversized.full_clean()

        spoofed_pdf = SubmissionFile(
            submission=submission,
            file=SimpleUploadedFile("portfolio.pdf", b"not a PDF"),
            original_name="portfolio.pdf",
        )
        with self.assertRaises(DjangoValidationError):
            spoofed_pdf.full_clean()

    def test_submission_file_download_is_private_and_attachment_only(self):
        assignment = LearningActivity.objects.create(
            title="Private file assignment",
            slug="private-file-assignment",
            activity_type=LearningActivity.ActivityType.ASSIGNMENT,
            publication_status=LearningActivity.PublicationStatus.PUBLISHED,
        )
        submission = ActivitySubmission.objects.create(
            learner=self.learner,
            activity=assignment,
            attempt_number=1,
        )
        storage = SubmissionFile._meta.get_field("file").storage
        original_location = storage.location
        with TemporaryDirectory() as private_directory:
            storage.location = private_directory
            try:
                uploaded = SubmissionFile(
                    submission=submission,
                    file=SimpleUploadedFile(
                        "portfolio.pdf",
                        b"%PDF-1.7 safe sample",
                        content_type="application/pdf",
                    ),
                    original_name="portfolio.pdf",
                )
                uploaded.full_clean()
                uploaded.save()
                file_id = uploaded.pk
                file_path = uploaded.file.name

                anonymous = self.client.get(
                    f"/api/activities/submission-files/{file_id}/"
                )
                self.assertEqual(anonymous.status_code, 403)

                self.client.force_authenticate(self.other_learner)
                other_learner = self.client.get(
                    f"/api/activities/submission-files/{file_id}/"
                )
                self.assertEqual(other_learner.status_code, 404)

                self.client.force_authenticate(self.learner)
                owner_response = self.client.get(
                    f"/api/activities/submission-files/{file_id}/"
                )
                self.assertEqual(owner_response.status_code, 200)
                self.assertIn("attachment", owner_response["Content-Disposition"])
                self.assertEqual(
                    b"".join(owner_response.streaming_content),
                    b"%PDF-1.7 safe sample",
                )

                private_url = f"/media/{file_path}"
                self.assertEqual(self.client.get(private_url).status_code, 404)
            finally:
                storage.location = original_location

    def test_assessment_weighting_and_progress_rollups_are_user_specific(self):
        assessment_activity = LearningActivity.objects.create(
            title="Course assessment",
            slug="course-assessment",
            activity_type=LearningActivity.ActivityType.ASSESSMENT,
            publication_status=LearningActivity.PublicationStatus.PUBLISHED,
            maximum_marks=100,
        )
        assessment = Assessment.objects.create(
            activity=assessment_activity,
            maximum_marks=100,
            pass_mark=50,
        )
        component = AssessmentComponent(
            assessment=assessment,
            activity=self.quiz_activity,
            weight_percent=Decimal("60"),
            maximum_marks=4,
            display_order=0,
        )
        component.full_clean()
        component.save()
        over_weight = AssessmentComponent(
            assessment=assessment,
            activity=LearningActivity.objects.create(
                title="Assignment",
                slug="assessment-assignment",
                activity_type=LearningActivity.ActivityType.ASSIGNMENT,
                publication_status=LearningActivity.PublicationStatus.PUBLISHED,
            ),
            weight_percent=Decimal("41"),
            maximum_marks=10,
            display_order=1,
        )
        with self.assertRaises(DjangoValidationError):
            over_weight.full_clean()

        pathway = LearningPathway.objects.create(
            title="CSS Journey",
            slug="css-journey",
            description="CSS",
            publication_status=LearningPathway.PublicationStatus.PUBLISHED,
        )
        PathwayCourse.objects.create(pathway=pathway, course=self.course)
        programme = AcademicProgramme.objects.create(
            title="Computing",
            slug="computing",
            description="Degree",
            qualification_type="Bachelor",
        )
        node = ProgrammeNode.objects.create(
            programme=programme, title="Web", node_type="Module"
        )
        ProgrammeNodeCourse.objects.create(node=node, course=self.course)

        self.client.force_authenticate(self.learner)
        lesson_progress = self.client.post(
            f"/api/progress/lessons/{self.lesson.pk}/",
            {"action": "complete", "seconds": 70},
            format="json",
        )
        self.assertEqual(lesson_progress.status_code, 200)
        self.assertEqual(lesson_progress.data["time_spent_seconds"], 70)
        set_progress(
            self.learner,
            self.quiz_activity,
            completed=True,
            score=4,
            maximum_score=4,
        )
        refresh_all_progress(self.learner)
        self.assertEqual(
            get_progress(self.learner, assessment_activity).score,
            Decimal("60.00"),
        )
        response = self.client.get("/api/progress/summary/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data["by_type"]["course"][0]["completion_percent"], "100.00"
        )
        self.assertEqual(
            response.data["by_type"]["course"][0]["target_slug"],
            self.course.slug,
        )
        self.assertEqual(
            response.data["by_type"]["learningpathway"][0]["completion_percent"],
            "100.00",
        )
        self.assertEqual(
            response.data["by_type"]["academicprogramme"][0]["completion_percent"],
            "100.00",
        )
        self.assertEqual(response.data["counts"]["time_spent_seconds"], 70)
        self.assertEqual(
            self.client.get(
                "/api/progress/"
            ).data["count"],
            ProgressRecord.objects.filter(learner=self.learner).count(),
        )
        self.client.force_authenticate(self.other_learner)
        self.assertEqual(self.client.get("/api/progress/").data["count"], 0)

    @override_settings(
        DEBUG=True,
        AUTO_LOGIN=True,
        AUTO_LOGIN_USERNAME="mylearning-owner",
    )
    def test_local_development_auto_login_uses_a_staff_owner(self):
        current = self.client.get("/api/auth/me/")

        self.assertEqual(current.status_code, 200)
        self.assertTrue(current.data["authenticated"])
        self.assertTrue(current.data["is_staff"])
        self.assertEqual(current.data["username"], "mylearning-owner")

        owner = User.objects.get(username="mylearning-owner")
        self.assertTrue(owner.is_superuser)
        self.assertTrue(owner.is_staff)

    def test_session_login_requires_credentials_and_returns_current_user(self):
        anonymous_session = self.client.get("/api/auth/me/")
        self.assertEqual(anonymous_session.status_code, 200)
        self.assertFalse(anonymous_session.data["authenticated"])
        self.client.get("/api/auth/csrf/")
        denied = self.client.post(
            "/api/auth/login/",
            {"username": "learner-one", "password": "wrong"},
            format="json",
        )
        self.assertEqual(denied.status_code, 400)
        logged_in = self.client.post(
            "/api/auth/login/",
            {"username": "learner-one", "password": "safe-test-password"},
            format="json",
        )
        self.assertEqual(logged_in.status_code, 200)
        self.assertTrue(logged_in.data["authenticated"])
        self.assertIn("csrfToken", logged_in.data)
        self.assertTrue(logged_in.data["is_staff"] is False)
        current = self.client.get("/api/auth/me/")
        self.assertEqual(current.status_code, 200)
        self.assertEqual(current.data["username"], "learner-one")
        self.client.post("/api/auth/logout/", {}, format="json")
        self.assertFalse(
            self.client.get("/api/auth/me/").data["authenticated"]
        )

    def test_session_login_requires_a_valid_csrf_token(self):
        csrf_client = APIClient(enforce_csrf_checks=True)
        denied = csrf_client.post(
            "/api/auth/login/",
            {"username": "learner-one", "password": "safe-test-password"},
            format="json",
        )
        self.assertEqual(denied.status_code, 403)

        csrf_client.get("/api/auth/csrf/")
        csrf_token = csrf_client.cookies["csrftoken"].value
        logged_in = csrf_client.post(
            "/api/auth/login/",
            {"username": "learner-one", "password": "safe-test-password"},
            format="json",
            HTTP_X_CSRFTOKEN=csrf_token,
        )
        self.assertEqual(logged_in.status_code, 200)
        rotated_token = logged_in.data["csrfToken"]
        self.assertTrue(rotated_token)
