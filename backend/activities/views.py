import random
from decimal import Decimal
from django.utils.text import slugify

from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError, transaction
from django.db.models import Count, Max, Q
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import IsAdminUser, IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.views import APIView

from courses.models import Course, CourseSection, CourseTopic, Lesson
from pathways.models import LearningPathway
from programmes.models import AcademicProgramme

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
    validate_submission_file,
)
from .permissions import PublishedActivityReadOnly
from .progress import get_progress, refresh_all_progress, set_progress
from .serializers import (
    ActivitySubmissionSerializer,
    AssessmentComponentSerializer,
    AssessmentSerializer,
    LearningActivityDetailSerializer,
    LearningActivityListSerializer,
    LearningActivityWriteSerializer,
    LessonProgressActionSerializer,
    ProgressRecordSerializer,
    QuizActivitySerializer,
    QuizAnswerInputSerializer,
    QuizAttemptSerializer,
    QuizQuestionAdminSerializer,
    QuizQuestionLearnerSerializer,
    SubmissionGradeSerializer,
)


def available_activity_or_404(slug, activity_type=None):
    activity = get_object_or_404(
        LearningActivity.objects.prefetch_related(
            "placements", "quiz_configuration__questions"
        ),
        slug=slug,
        publication_status=LearningActivity.PublicationStatus.PUBLISHED,
    )
    if activity_type and activity.activity_type != activity_type:
        raise ValidationError({"detail": "This activity has a different type."})
    if not activity.is_available():
        raise PermissionDenied("This activity is not currently available.")
    return activity


def validate_activity(activity):
    issues = []
    if not activity.title.strip():
        issues.append("Activity title is required.")
    if not activity.instructions.strip() and activity.activity_type in {
        LearningActivity.ActivityType.ASSIGNMENT,
        LearningActivity.ActivityType.PROJECT,
        LearningActivity.ActivityType.ASSESSMENT,
    }:
        issues.append("Activity instructions are required.")
    if activity.activity_type == LearningActivity.ActivityType.QUIZ:
        quiz = getattr(activity, "quiz_configuration", None)
        if quiz is None:
            issues.append("Missing quiz configuration.")
        elif not quiz.questions.exists():
            issues.append("Quiz needs at least one question.")
        else:
            for question in quiz.questions.all():
                if not question.prompt.strip():
                    issues.append("A quiz question has no prompt.")
                if question.question_type in {
                    QuizQuestion.QuestionType.MULTIPLE_CHOICE,
                    QuizQuestion.QuestionType.TRUE_FALSE,
                } and not question.correct_answer:
                    issues.append(
                        f"Question '{question.prompt[:30]}' has no correct answer."
                    )
    if activity.activity_type == LearningActivity.ActivityType.ASSESSMENT:
        assessment = getattr(activity, "assessment", None)
        if assessment is None:
            issues.append("Missing assessment configuration.")
        elif not assessment.components.exists():
            issues.append("Assessment needs at least one component.")
        elif sum(
            (component.weight_percent for component in assessment.components.all()),
            Decimal("0"),
        ) != Decimal("100"):
            issues.append("Assessment component weights must total 100%.")
    return issues


def available_activities(queryset):
    now = timezone.now()
    return queryset.filter(
        Q(available_from__isnull=True) | Q(available_from__lte=now),
        Q(available_until__isnull=True) | Q(available_until__gte=now),
    )


class LearningActivityViewSet(viewsets.ModelViewSet):
    permission_classes = [PublishedActivityReadOnly]
    lookup_field = "slug"
    search_fields = ["title", "description", "instructions"]
    ordering_fields = ["title", "activity_type", "created_at", "due_at"]

    def destroy(self, request, *args, **kwargs):
        activity = self.get_object()
        submission_count = activity.submissions.count()
        if submission_count:
            return Response(
                {
                    "detail": "This activity has learner submissions.",
                    "submissions": submission_count,
                },
                status=status.HTTP_409_CONFLICT,
            )
        return super().destroy(request, *args, **kwargs)

    def get_queryset(self):
        queryset = LearningActivity.objects.annotate(
            question_count=Count("quiz_configuration__questions", distinct=True)
        ).prefetch_related("placements")
        if not self.request.user.is_staff:
            queryset = queryset.filter(
                publication_status=LearningActivity.PublicationStatus.PUBLISHED
            )
            queryset = available_activities(queryset)
        activity_type = self.request.query_params.get("activity_type")
        publication_status = self.request.query_params.get("publication_status")
        if activity_type:
            queryset = queryset.filter(activity_type=activity_type)
        if publication_status and self.request.user.is_staff:
            queryset = queryset.filter(publication_status=publication_status)
        return queryset

    def get_serializer_class(self):
        if self.action == "list":
            return LearningActivityListSerializer
        if self.action in {"create", "update", "partial_update"}:
            return LearningActivityWriteSerializer
        return LearningActivityDetailSerializer

    @action(detail=True, methods=["post"])
    def publish(self, request, slug=None):
        activity = self.get_object()
        issues = validate_activity(activity)
        if issues:
            return Response(
                {
                    "detail": "Resolve validation issues before publishing.",
                    "issues": issues,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        activity.publication_status = LearningActivity.PublicationStatus.PUBLISHED
        activity.save(update_fields=["publication_status", "updated_at"])
        return Response(LearningActivityDetailSerializer(
            activity, context=self.get_serializer_context()
        ).data)

    @action(detail=True, methods=["post"])
    def archive(self, request, slug=None):
        activity = self.get_object()
        activity.publication_status = LearningActivity.PublicationStatus.ARCHIVED
        activity.save(update_fields=["publication_status", "updated_at"])
        return Response(LearningActivityDetailSerializer(
            activity, context=self.get_serializer_context()
        ).data)

    @action(detail=True, methods=["get"])
    def validate_content(self, request, slug=None):
        activity = self.get_object()
        issues = validate_activity(activity)
        return Response({"valid": not issues, "issues": issues})

    @action(detail=True, methods=["get"])
    def references(self, request, slug=None):
        activity = self.get_object()
        return Response(
            {
                "placements": [
                    {
                        "id": placement.id,
                        "course_id": placement.course_id,
                        "lesson_id": placement.lesson_id,
                        "programme_node_id": placement.programme_node_id,
                    }
                    for placement in activity.placements.all()
                ],
                "submissions": activity.submissions.count(),
                "assessment_components": activity.assessment_components.count(),
            }
        )

    @action(detail=True, methods=["post"])
    def duplicate(self, request, slug=None):
        source = self.get_object()
        base_slug = f"{source.slug}-copy"
        duplicate_slug = base_slug
        counter = 2
        while LearningActivity.objects.filter(slug=duplicate_slug).exists():
            duplicate_slug = f"{base_slug}-{counter}"
            counter += 1
        with transaction.atomic():
            duplicate_activity = LearningActivity.objects.create(
                title=f"{source.title} (Copy)",
                slug=duplicate_slug,
                description=source.description,
                instructions=source.instructions,
                activity_type=source.activity_type,
                publication_status=LearningActivity.PublicationStatus.DRAFT,
                available_from=source.available_from,
                available_until=source.available_until,
                due_at=source.due_at,
                completion_requirements=source.completion_requirements,
                requirements=source.requirements,
                maximum_attempts=source.maximum_attempts,
                allow_late_submission=source.allow_late_submission,
                maximum_marks=source.maximum_marks,
            )
            for placement in source.placements.all():
                ActivityPlacement.objects.create(
                    activity=duplicate_activity,
                    course=placement.course,
                    lesson=placement.lesson,
                    programme_node=placement.programme_node,
                    display_order=placement.display_order,
                    required=placement.required,
                    weight_percent=placement.weight_percent,
                )
            if source.activity_type == LearningActivity.ActivityType.QUIZ:
                source_quiz = getattr(source, "quiz_configuration", None)
                if source_quiz:
                    quiz = QuizConfiguration.objects.create(
                        activity=duplicate_activity,
                        pass_mark=source_quiz.pass_mark,
                        randomize_question_order=source_quiz.randomize_question_order,
                        randomize_answer_options=source_quiz.randomize_answer_options,
                    )
                    for question in source_quiz.questions.all():
                        QuizQuestion.objects.create(
                            quiz=quiz,
                            prompt=question.prompt,
                            question_type=question.question_type,
                            answer_options=question.answer_options,
                            correct_answer=question.correct_answer,
                            explanation=question.explanation,
                            marks=question.marks,
                            display_order=question.display_order,
                        )
            elif source.activity_type == LearningActivity.ActivityType.ASSESSMENT:
                source_assessment = getattr(source, "assessment", None)
                if source_assessment:
                    assessment = Assessment.objects.create(
                        activity=duplicate_activity,
                        maximum_marks=source_assessment.maximum_marks,
                        pass_mark=source_assessment.pass_mark,
                    )
                    for component in source_assessment.components.all():
                        AssessmentComponent.objects.create(
                            assessment=assessment,
                            activity=component.activity,
                            weight_percent=component.weight_percent,
                            maximum_marks=component.maximum_marks,
                            required=component.required,
                            display_order=component.display_order,
                        )
        return Response(
            LearningActivityDetailSerializer(
                duplicate_activity,
                context=self.get_serializer_context(),
            ).data,
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["get", "post"], permission_classes=[IsAdminUser])
    def questions(self, request, slug=None):
        activity = self.get_object()
        if activity.activity_type != LearningActivity.ActivityType.QUIZ:
            raise ValidationError({"detail": "Questions can only be added to quizzes."})
        configuration = activity.quiz_configuration
        if request.method == "GET":
            return Response(
                QuizQuestionAdminSerializer(
                    configuration.questions.all(), many=True
                ).data
            )
        question_data = request.data.copy()
        if "display_order" not in question_data:
            maximum_order = configuration.questions.aggregate(
                maximum=Max("display_order")
            )["maximum"]
            question_data["display_order"] = (
                maximum_order if maximum_order is not None else -1
            ) + 1
        serializer = QuizQuestionAdminSerializer(data=question_data)
        serializer.is_valid(raise_exception=True)
        if configuration.questions.filter(
            display_order=serializer.validated_data["display_order"]
        ).exists():
            raise ValidationError(
                {"display_order": "This quiz question position is already in use."}
            )
        question = serializer.save(quiz=configuration)
        return Response(
            QuizQuestionAdminSerializer(question).data,
            status=status.HTTP_201_CREATED,
        )

    @action(
        detail=True,
        methods=["patch", "delete"],
        permission_classes=[IsAdminUser],
        url_path=r"questions/(?P<question_id>[^/.]+)",
    )
    def question(self, request, slug=None, question_id=None):
        activity = self.get_object()
        question = get_object_or_404(
            activity.quiz_configuration.questions, pk=question_id
        )
        if request.method == "DELETE":
            question.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        serializer = QuizQuestionAdminSerializer(
            question, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        requested_order = serializer.validated_data.get(
            "display_order", question.display_order
        )
        if activity.quiz_configuration.questions.filter(
            display_order=requested_order
        ).exclude(pk=question.pk).exists():
            raise ValidationError(
                {"display_order": "This quiz question position is already in use."}
            )
        return Response(QuizQuestionAdminSerializer(serializer.save()).data)


class QuizViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAuthenticatedOrReadOnly]
    serializer_class = QuizActivitySerializer
    lookup_field = "slug"
    search_fields = ["title", "description"]
    ordering_fields = ["title", "created_at", "due_at"]

    def get_queryset(self):
        queryset = LearningActivity.objects.filter(
            activity_type=LearningActivity.ActivityType.QUIZ,
            publication_status=LearningActivity.PublicationStatus.PUBLISHED,
        ).select_related("quiz_configuration").prefetch_related(
            "quiz_configuration__questions", "placements"
        )
        return available_activities(queryset)

    @action(detail=True, methods=["get"], permission_classes=[IsAuthenticated])
    def attempts(self, request, slug=None):
        activity = available_activity_or_404(
            slug, LearningActivity.ActivityType.QUIZ
        )
        attempts = activity.quiz_configuration.attempts.filter(
            learner=request.user
        ).prefetch_related("answers__question", "quiz__questions")
        return Response(
            QuizAttemptSerializer(
                attempts, many=True, context=self.get_serializer_context()
            ).data
        )

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    @transaction.atomic
    def start_attempt(self, request, slug=None):
        quiz_activity = available_activity_or_404(
            slug, LearningActivity.ActivityType.QUIZ
        )
        quiz = QuizConfiguration.objects.select_for_update().get(
            activity=quiz_activity
        )
        previous_count = quiz.attempts.filter(learner=request.user).count()
        max_attempts = quiz_activity.maximum_attempts
        if max_attempts and previous_count >= max_attempts:
            raise ValidationError({"detail": "The maximum number of quiz attempts has been reached."})
        questions = list(quiz.questions.order_by("display_order", "id"))
        if not questions:
            raise ValidationError({"detail": "This quiz has no questions yet."})
        maximum_marks = sum(
            (question.marks for question in questions), Decimal("0")
        )
        if quiz.pass_mark > maximum_marks:
            raise ValidationError(
                {"detail": "The configured pass mark exceeds the quiz's total marks."}
            )
        question_order = [question.pk for question in questions]
        if quiz.randomize_question_order:
            random.shuffle(question_order)
        answer_option_orders = {}
        if quiz.randomize_answer_options:
            for question in questions:
                if question.question_type == QuizQuestion.QuestionType.MULTIPLE_CHOICE:
                    option_ids = [
                        option["id"] for option in question.answer_options
                    ]
                    random.shuffle(option_ids)
                    answer_option_orders[str(question.pk)] = option_ids
        attempt = QuizAttempt.objects.create(
            learner=request.user,
            quiz=quiz,
            attempt_number=previous_count + 1,
            question_order=question_order,
            answer_option_orders=answer_option_orders,
            maximum_marks=maximum_marks,
        )
        return Response(
            QuizAttemptSerializer(
                attempt, context=self.get_serializer_context()
            ).data,
            status=status.HTTP_201_CREATED,
        )


class QuizAttemptSubmitView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, attempt_id):
        attempt = get_object_or_404(
            QuizAttempt.objects.select_for_update()
            .select_related("quiz__activity")
            .prefetch_related("quiz__questions"),
            pk=attempt_id,
            learner=request.user,
        )
        if attempt.status != QuizAttempt.Status.IN_PROGRESS:
            raise ValidationError({"detail": "This quiz attempt has already been submitted."})
        answers_payload = request.data.get("answers")
        if not isinstance(answers_payload, list):
            raise ValidationError({"answers": "Provide a list of question answers."})
        answer_serializer = QuizAnswerInputSerializer(data=answers_payload, many=True)
        answer_serializer.is_valid(raise_exception=True)
        submitted_answers = {
            answer["question_id"]: answer["response"]
            for answer in answer_serializer.validated_data
        }
        if len(submitted_answers) != len(answers_payload):
            raise ValidationError({"answers": "A question can only be answered once."})
        try:
            time_spent_seconds = int(request.data.get("time_spent_seconds", 0))
        except (TypeError, ValueError):
            raise ValidationError(
                {"time_spent_seconds": "Provide a non-negative integer number of seconds."}
            )
        if time_spent_seconds < 0:
            raise ValidationError(
                {"time_spent_seconds": "Time spent cannot be negative."}
            )
        question_map = {
            question.pk: question for question in attempt.quiz.questions.all()
        }
        if not set(attempt.question_order).issubset(question_map):
            raise ValidationError(
                {"detail": "Quiz questions changed after this attempt began. Start a new attempt."}
            )
        if set(submitted_answers) - set(attempt.question_order):
            raise ValidationError({"answers": "An answer references a question outside this quiz."})

        score = Decimal("0")
        for question_id in attempt.question_order:
            question = question_map[question_id]
            response = submitted_answers.get(question_id)
            is_correct = grade_answer(question, response)
            awarded = question.marks if is_correct else Decimal("0")
            score += awarded
            QuizAnswer.objects.create(
                attempt=attempt,
                question=question,
                response={} if response is None else response,
                is_correct=is_correct,
                marks_awarded=awarded,
            )
        attempt.score = score
        attempt.passed = score >= attempt.quiz.pass_mark
        attempt.status = QuizAttempt.Status.SUBMITTED
        attempt.submitted_at = timezone.now()
        attempt.time_spent_seconds = time_spent_seconds
        attempt.save()
        must_pass = attempt.quiz.activity.completion_requirements.get(
            "must_pass", True
        )
        complete = attempt.passed if must_pass else True
        percent = Decimal("100") if complete else (
            score / attempt.maximum_marks * 100
            if attempt.maximum_marks
            else Decimal("0")
        )
        set_progress(
            request.user,
            attempt.quiz.activity,
            percent=percent,
            completed=complete,
            score=score,
            maximum_score=attempt.maximum_marks,
            attempts=attempt.attempt_number,
            seconds=attempt.time_spent_seconds,
        )
        refresh_all_progress(request.user)
        return Response(
            QuizAttemptSerializer(
                attempt,
                context={"request": request},
            ).data
        )


def grade_answer(question, response):
    # An omitted response is a valid unanswered item and earns zero marks.
    if response is None or response == {}:
        return False
    if question.question_type == QuizQuestion.QuestionType.MULTIPLE_CHOICE:
        if not isinstance(response, list) or not all(
            isinstance(value, str) for value in response
        ):
            raise ValidationError(
                {"answers": f"Question {question.pk} expects option ids."}
            )
        option_ids = {option["id"] for option in question.answer_options}
        if not set(response).issubset(option_ids) or len(set(response)) != len(response):
            raise ValidationError(
                {"answers": f"Question {question.pk} has an invalid option id."}
            )
        return set(response) == set(question.correct_answer)
    if question.question_type == QuizQuestion.QuestionType.TRUE_FALSE:
        if not isinstance(response, bool):
            raise ValidationError(
                {"answers": f"Question {question.pk} expects true or false."}
            )
        return response is question.correct_answer
    if not isinstance(response, str):
        raise ValidationError(
            {"answers": f"Question {question.pk} expects a short text answer."}
        )
    normalized = " ".join(response.split()).casefold()
    return normalized in {
        " ".join(answer.split()).casefold()
        for answer in question.correct_answer
    }


class AssignmentViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAuthenticatedOrReadOnly]
    serializer_class = LearningActivityDetailSerializer
    lookup_field = "slug"
    parser_classes = [JSONParser, MultiPartParser, FormParser]
    search_fields = ["title", "description", "instructions"]
    ordering_fields = ["title", "due_at", "created_at"]

    def get_queryset(self):
        queryset = LearningActivity.objects.filter(
            activity_type__in=[
                LearningActivity.ActivityType.ASSIGNMENT,
                LearningActivity.ActivityType.PROJECT,
            ],
            publication_status=LearningActivity.PublicationStatus.PUBLISHED,
        ).prefetch_related("placements")
        return available_activities(queryset)

    @action(
        detail=True,
        methods=["get", "post"],
        permission_classes=[IsAuthenticated],
        parser_classes=[JSONParser, MultiPartParser, FormParser],
    )
    @transaction.atomic
    def submissions(self, request, slug=None):
        activity = available_activity_or_404(slug)
        activity = LearningActivity.objects.select_for_update().get(pk=activity.pk)
        if activity.activity_type not in {
            LearningActivity.ActivityType.ASSIGNMENT,
            LearningActivity.ActivityType.PROJECT,
        }:
            raise ValidationError({"detail": "Only assignments and projects accept submissions."})
        submissions = activity.submissions.filter(learner=request.user).prefetch_related("files")
        if request.method == "GET":
            return Response(
                ActivitySubmissionSerializer(submissions, many=True).data
            )
        latest = submissions.order_by("-attempt_number").first()
        if latest and latest.status in {
            ActivitySubmission.Status.SUBMITTED,
            ActivitySubmission.Status.GRADED,
        } and not activity.completion_requirements.get("allow_resubmission", True):
            raise ValidationError({"detail": "Resubmissions are disabled for this activity."})
        if activity.maximum_attempts and submissions.count() >= activity.maximum_attempts:
            raise ValidationError({"detail": "The maximum number of submissions has been reached."})
        if (
            activity.due_at
            and timezone.now() > activity.due_at
            and not activity.allow_late_submission
        ):
            raise ValidationError({"detail": "The submission deadline has passed."})
        status_value = request.data.get("status", ActivitySubmission.Status.SUBMITTED)
        if status_value not in {
            ActivitySubmission.Status.DRAFT,
            ActivitySubmission.Status.SUBMITTED,
        }:
            raise ValidationError({"status": "Submissions can be saved as draft or submitted."})
        files = request.FILES.getlist("files")
        for uploaded_file in files:
            try:
                validate_submission_file(uploaded_file)
            except DjangoValidationError as error:
                raise ValidationError({"files": error.messages}) from error
        text = request.data.get("submission_text", "")
        repository_url = request.data.get("repository_url", "")
        try:
            time_spent_seconds = int(request.data.get("time_spent_seconds", 0))
        except (TypeError, ValueError):
            raise ValidationError(
                {"time_spent_seconds": "Provide a non-negative integer number of seconds."}
            )
        if time_spent_seconds < 0:
            raise ValidationError(
                {"time_spent_seconds": "Time spent cannot be negative."}
            )
        if (
            status_value == ActivitySubmission.Status.SUBMITTED
            and not text.strip()
            and not repository_url.strip()
            and not files
        ):
            raise ValidationError(
                {"submission_text": "Include submission text, a repository URL, or at least one file."}
            )
        submission = ActivitySubmission.objects.create(
            learner=request.user,
            activity=activity,
            attempt_number=submissions.count() + 1,
            submission_text=text,
            repository_url=repository_url,
            status=status_value,
            submitted_at=timezone.now()
            if status_value == ActivitySubmission.Status.SUBMITTED
            else None,
            time_spent_seconds=time_spent_seconds,
        )
        for uploaded_file in files:
            file_record = SubmissionFile(
                submission=submission,
                file=uploaded_file,
                original_name=uploaded_file.name.replace("\\", "/").rsplit("/", 1)[-1][
                    :255
                ],
            )
            file_record.full_clean()
            file_record.save()
        if status_value == ActivitySubmission.Status.SUBMITTED:
            complete = not activity.completion_requirements.get(
                "requires_grade", False
            )
            set_progress(
                request.user,
                activity,
                percent=100 if complete else 50,
                completed=complete,
                attempts=submission.attempt_number,
                seconds=submission.time_spent_seconds,
            )
            refresh_all_progress(request.user)
        return Response(
            ActivitySubmissionSerializer(submission).data,
            status=status.HTTP_201_CREATED,
        )


class GradeSubmissionView(APIView):
    permission_classes = [IsAdminUser]

    def patch(self, request, submission_id):
        submission = get_object_or_404(
            ActivitySubmission.objects.select_related("activity", "learner"),
            pk=submission_id,
        )
        serializer = SubmissionGradeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        score = serializer.validated_data["score"]
        if score < 0 or score > submission.activity.maximum_marks:
            raise ValidationError(
                {"score": "Score must be between zero and the activity's maximum marks."}
            )
        submission.score = score
        submission.feedback = serializer.validated_data.get("feedback", "")
        submission.status = ActivitySubmission.Status.GRADED
        submission.graded_by = request.user
        submission.graded_at = timezone.now()
        submission.save(
            update_fields=[
                "score",
                "feedback",
                "status",
                "graded_by",
                "graded_at",
            ]
        )
        passed = score >= Decimal(
            str(submission.activity.completion_requirements.get("pass_mark", 0))
        )
        complete = passed or not submission.activity.completion_requirements.get(
            "must_pass", False
        )
        set_progress(
            submission.learner,
            submission.activity,
            percent=Decimal("100")
            if complete
            else score / submission.activity.maximum_marks * 100
            if submission.activity.maximum_marks
            else 0,
            completed=complete,
            score=score,
            maximum_score=submission.activity.maximum_marks,
            attempts=submission.attempt_number,
            seconds=submission.time_spent_seconds,
        )
        refresh_all_progress(submission.learner)
        return Response(ActivitySubmissionSerializer(submission).data)


class SubmissionFileDownloadView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, file_id):
        submission_file = get_object_or_404(
            SubmissionFile.objects.select_related("submission"),
            pk=file_id,
        )
        if (
            not request.user.is_staff
            and submission_file.submission.learner_id != request.user.id
        ):
            raise Http404
        if not submission_file.file:
            raise Http404
        try:
            file_handle = submission_file.file.open("rb")
        except FileNotFoundError as error:
            raise Http404 from error
        response = FileResponse(
            file_handle,
            as_attachment=True,
            filename=submission_file.original_name,
            content_type="application/octet-stream",
        )
        response["Cache-Control"] = "private, no-store"
        response["X-Content-Type-Options"] = "nosniff"
        return response


class AssessmentViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAuthenticatedOrReadOnly]
    serializer_class = AssessmentSerializer

    def get_queryset(self):
        queryset = Assessment.objects.select_related("activity").prefetch_related(
            "components__activity"
        )
        if self.request.user.is_staff:
            return queryset
        activity_queryset = available_activities(
            LearningActivity.objects.filter(
                publication_status=LearningActivity.PublicationStatus.PUBLISHED
            )
        )
        return queryset.filter(activity__in=activity_queryset)


class AssessmentComponentCreateView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, assessment_id):
        assessment = get_object_or_404(Assessment, pk=assessment_id)
        serializer = AssessmentComponentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        component = AssessmentComponent(
            assessment=assessment, **serializer.validated_data
        )
        try:
            component.full_clean()
            component.save()
        except DjangoValidationError as error:
            raise ValidationError(error.message_dict) from error
        return Response(
            AssessmentComponentSerializer(component).data,
            status=status.HTTP_201_CREATED,
        )


class AssessmentComponentDetailView(APIView):
    permission_classes = [IsAdminUser]

    def patch(self, request, component_id):
        component = get_object_or_404(
            AssessmentComponent.objects.select_related("assessment"),
            pk=component_id,
        )
        serializer = AssessmentComponentSerializer(
            component,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        for field, value in serializer.validated_data.items():
            setattr(component, field, value)
        try:
            component.full_clean()
            component.save()
        except DjangoValidationError as error:
            raise ValidationError(error.message_dict) from error
        return Response(AssessmentComponentSerializer(component).data)

    def delete(self, request, component_id):
        component = get_object_or_404(AssessmentComponent, pk=component_id)
        component.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ProgressSummaryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        records = list(
            ProgressRecord.objects.filter(learner=request.user)
            .select_related("content_type")
            .prefetch_related("target")
        )
        grouped_records = {}
        for record in records:
            grouped_records.setdefault(record.content_type.model, []).append(record)
        grouped = {
            model_name: ProgressRecordSerializer(
                grouped_records.get(model_name, []),
                many=True,
            ).data
            for model_name in [
                "lesson", "coursetopic", "coursesection", "course",
                "learningactivity", "learningpathway", "academicprogramme",
                "programmenode",
            ]
        }
        all_records = records
        assessment_activity_ids = set(
            Assessment.objects.values_list("activity_id", flat=True)
        )
        tracked_units = [
            item
            for item in all_records
            if item.content_type.model == "lesson"
            or (
                item.content_type.model == "learningactivity"
                and item.object_id not in assessment_activity_ids
            )
        ]
        completed_count = sum(
            item.status == ProgressRecord.Status.COMPLETED
            for item in all_records
        )
        return Response(
            {
                "counts": {
                    "tracked": len(all_records),
                    "completed": completed_count,
                    "in_progress": sum(
                        item.status == ProgressRecord.Status.IN_PROGRESS
                        for item in all_records
                    ),
                    "time_spent_seconds": sum(
                        item.time_spent_seconds for item in tracked_units
                    ),
                },
                "by_type": grouped,
                "recent": ProgressRecordSerializer(
                    sorted(
                        records,
                        key=lambda item: item.updated_at,
                        reverse=True,
                    )[:8],
                    many=True,
                ).data,
            }
        )


class ProgressRecordViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ProgressRecordSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ProgressRecord.objects.filter(
            learner=self.request.user
        ).select_related("content_type").prefetch_related("target")


class LessonProgressView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, lesson_id):
        action_serializer = LessonProgressActionSerializer(data=request.data)
        action_serializer.is_valid(raise_exception=True)
        action_name = action_serializer.validated_data["action"]
        seconds = action_serializer.validated_data["seconds"]
        lesson = get_object_or_404(
            Lesson,
            pk=lesson_id,
            publication_status=Lesson.PublicationStatus.PUBLISHED,
        )
        if action_name == "complete":
            set_progress(
                request.user,
                lesson,
                completed=True,
                seconds=seconds,
            )
        elif action_name == "start":
            record = get_progress(request.user, lesson)
            if record.started_at is None:
                record.started_at = timezone.now()
                record.status = ProgressRecord.Status.IN_PROGRESS
                record.save(update_fields=["started_at", "status", "updated_at"])
        elif action_name == "time":
            set_progress(request.user, lesson, seconds=seconds)
        else:
            raise ValidationError({"action": "Use start, complete, or time."})
        refresh_all_progress(request.user)
        return Response(
            ProgressRecordSerializer(get_progress(request.user, lesson)).data
        )


class ActivityTimeProgressView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, activity_id):
        activity = get_object_or_404(
            LearningActivity,
            pk=activity_id,
            publication_status=LearningActivity.PublicationStatus.PUBLISHED,
        )
        try:
            seconds = int(request.data.get("seconds", 0))
        except (TypeError, ValueError):
            raise ValidationError({"seconds": "Provide a non-negative number of seconds."})
        if seconds < 0 or seconds > 3600:
            raise ValidationError({"seconds": "A time update must be between 0 and 3600 seconds."})
        set_progress(request.user, activity, seconds=seconds)
        refresh_all_progress(request.user)
        return Response(
            ProgressRecordSerializer(get_progress(request.user, activity)).data
        )
