from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from django.urls import reverse
from django.utils import timezone
from rest_framework import serializers

from courses.models import Course, Lesson
from programmes.models import ProgrammeNode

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


class ActivityPlacementSerializer(serializers.ModelSerializer):
    class Meta:
        model = ActivityPlacement
        fields = [
            "id",
            "course",
            "lesson",
            "programme_node",
            "display_order",
            "required",
            "weight_percent",
        ]
        read_only_fields = ["id"]

    def validate(self, attrs):
        instance = self.instance
        selected = [
            attrs.get("course", instance.course if instance else None),
            attrs.get("lesson", instance.lesson if instance else None),
            attrs.get(
                "programme_node",
                instance.programme_node if instance else None,
            ),
        ]
        if sum(item is not None for item in selected) != 1:
            raise serializers.ValidationError(
                "Choose exactly one course, lesson, or programme node."
            )
        return attrs


class LearningActivityLinkSerializer(serializers.ModelSerializer):
    assessment_id = serializers.SerializerMethodField()

    class Meta:
        model = LearningActivity
        fields = [
            "id",
            "title",
            "slug",
            "activity_type",
            "description",
            "due_at",
            "maximum_marks",
            "assessment_id",
        ]

    def get_assessment_id(self, obj):
        assessment = getattr(obj, "assessment", None)
        return assessment.pk if assessment else None


class ActivityPlacementDetailSerializer(serializers.ModelSerializer):
    activity = LearningActivityLinkSerializer(read_only=True)

    class Meta:
        model = ActivityPlacement
        fields = ["id", "activity", "display_order", "required", "weight_percent"]


def visible_activity_placements(target, context):
    placements = list(target.activity_placements.all())
    request = context.get("request")
    if request is None or not request.user.is_staff:
        now = timezone.now()
        placements = [
            placement
            for placement in placements
            if placement.activity.is_available(now)
        ]
    placements.sort(key=lambda placement: (placement.display_order, placement.pk))
    return ActivityPlacementDetailSerializer(
        placements,
        many=True,
        context=context,
    ).data


class LearningActivityListSerializer(serializers.ModelSerializer):
    class Meta:
        model = LearningActivity
        fields = [
            "id",
            "title",
            "slug",
            "description",
            "activity_type",
            "publication_status",
            "available_from",
            "available_until",
            "due_at",
            "maximum_marks",
        ]


class LearningActivityDetailSerializer(LearningActivityListSerializer):
    placements = ActivityPlacementSerializer(many=True, read_only=True)
    requirements = serializers.ListField(child=serializers.CharField(), read_only=True)

    class Meta(LearningActivityListSerializer.Meta):
        fields = LearningActivityListSerializer.Meta.fields + [
            "instructions",
            "completion_requirements",
            "requirements",
            "maximum_attempts",
            "allow_late_submission",
            "created_at",
            "updated_at",
            "placements",
        ]


class LearningActivityWriteSerializer(serializers.ModelSerializer):
    placements = ActivityPlacementSerializer(many=True, required=False)
    quiz_pass_mark = serializers.DecimalField(
        max_digits=8, decimal_places=2, min_value=0, required=False
    )
    randomize_question_order = serializers.BooleanField(required=False)
    randomize_answer_options = serializers.BooleanField(required=False)
    assessment_pass_mark = serializers.DecimalField(
        max_digits=8, decimal_places=2, min_value=0, required=False
    )

    class Meta:
        model = LearningActivity
        fields = [
            "title",
            "slug",
            "description",
            "instructions",
            "activity_type",
            "publication_status",
            "available_from",
            "available_until",
            "due_at",
            "completion_requirements",
            "requirements",
            "maximum_attempts",
            "allow_late_submission",
            "maximum_marks",
            "placements",
            "quiz_pass_mark",
            "randomize_question_order",
            "randomize_answer_options",
            "assessment_pass_mark",
        ]
        extra_kwargs = {"slug": {"required": False, "allow_blank": True}}

    def validate(self, attrs):
        start = attrs.get(
            "available_from",
            self.instance.available_from if self.instance else None,
        )
        end = attrs.get(
            "available_until",
            self.instance.available_until if self.instance else None,
        )
        if start and end and start >= end:
            raise serializers.ValidationError(
                {"available_until": "Availability must end after it starts."}
            )
        activity_type = attrs.get(
            "activity_type",
            self.instance.activity_type if self.instance else None,
        )
        if activity_type == LearningActivity.ActivityType.ASSESSMENT:
            maximum_marks = attrs.get(
                "maximum_marks",
                (
                    (self.instance.maximum_marks or Decimal("100"))
                    if self.instance
                    else Decimal("100")
                ),
            )
            pass_mark = attrs.get(
                "assessment_pass_mark",
                (
                    self.instance.assessment.pass_mark
                    if self.instance and hasattr(self.instance, "assessment")
                    else Decimal("0")
                ),
            )
            if pass_mark > maximum_marks:
                raise serializers.ValidationError(
                    {"assessment_pass_mark": "The pass mark cannot exceed maximum marks."}
                )
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        from django.utils.text import slugify

        placements = validated_data.pop("placements", [])
        quiz_pass_mark = validated_data.pop("quiz_pass_mark", Decimal("0"))
        randomize_questions = validated_data.pop("randomize_question_order", False)
        randomize_options = validated_data.pop("randomize_answer_options", False)
        assessment_pass_mark = validated_data.pop(
            "assessment_pass_mark", Decimal("0")
        )
        if not validated_data.get("slug"):
            validated_data["slug"] = slugify(validated_data["title"])
        activity = LearningActivity.objects.create(**validated_data)
        for placement in placements:
            ActivityPlacement.objects.create(activity=activity, **placement)
        if activity.activity_type == LearningActivity.ActivityType.QUIZ:
            QuizConfiguration.objects.create(
                activity=activity,
                pass_mark=quiz_pass_mark,
                randomize_question_order=randomize_questions,
                randomize_answer_options=randomize_options,
            )
        elif activity.activity_type == LearningActivity.ActivityType.ASSESSMENT:
            Assessment.objects.create(
                activity=activity,
                maximum_marks=activity.maximum_marks or Decimal("100"),
                pass_mark=assessment_pass_mark,
            )
        return activity

    @transaction.atomic
    def update(self, instance, validated_data):
        placements = validated_data.pop("placements", None)
        quiz_pass_mark = validated_data.pop("quiz_pass_mark", None)
        randomize_questions = validated_data.pop("randomize_question_order", None)
        randomize_options = validated_data.pop("randomize_answer_options", None)
        assessment_pass_mark = validated_data.pop("assessment_pass_mark", None)
        for name, value in validated_data.items():
            setattr(instance, name, value)
        instance.full_clean(exclude=["slug"])
        instance.save()
        if placements is not None:
            instance.placements.all().delete()
            for placement in placements:
                ActivityPlacement.objects.create(activity=instance, **placement)
        if instance.activity_type == LearningActivity.ActivityType.QUIZ:
            configuration, _ = QuizConfiguration.objects.get_or_create(
                activity=instance
            )
            if quiz_pass_mark is not None:
                configuration.pass_mark = quiz_pass_mark
            if randomize_questions is not None:
                configuration.randomize_question_order = randomize_questions
            if randomize_options is not None:
                configuration.randomize_answer_options = randomize_options
            configuration.save()
        if instance.activity_type == LearningActivity.ActivityType.ASSESSMENT:
            assessment, _ = Assessment.objects.get_or_create(
                activity=instance,
                defaults={
                    "maximum_marks": instance.maximum_marks or Decimal("100")
                },
            )
            assessment.maximum_marks = instance.maximum_marks or Decimal("100")
            if assessment_pass_mark is not None:
                assessment.pass_mark = assessment_pass_mark
            try:
                assessment.full_clean()
            except DjangoValidationError as error:
                raise serializers.ValidationError(error.message_dict) from error
            assessment.save()
        return instance


class QuizQuestionLearnerSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuizQuestion
        fields = [
            "id",
            "prompt",
            "question_type",
            "answer_options",
            "marks",
            "display_order",
        ]


class QuizQuestionAdminSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuizQuestion
        fields = [
            "id",
            "prompt",
            "question_type",
            "explanation",
            "answer_options",
            "correct_answer",
            "marks",
            "display_order",
        ]
        read_only_fields = ["id"]

    def validate(self, attrs):
        instance = self.instance or QuizQuestion()
        for field, value in attrs.items():
            setattr(instance, field, value)
        try:
            instance.full_clean(exclude=["quiz"])
        except DjangoValidationError as error:
            raise serializers.ValidationError(error.message_dict) from error
        return attrs


class QuizConfigurationSerializer(serializers.ModelSerializer):
    questions = serializers.SerializerMethodField()
    maximum_marks = serializers.SerializerMethodField()
    pass_mark = serializers.DecimalField(max_digits=8, decimal_places=2)

    class Meta:
        model = QuizConfiguration
        fields = [
            "pass_mark",
            "randomize_question_order",
            "randomize_answer_options",
            "maximum_marks",
            "questions",
        ]

    def get_questions(self, obj):
        return QuizQuestionLearnerSerializer(
            obj.questions.all(), many=True, context=self.context
        ).data

    def get_maximum_marks(self, obj):
        return sum(
            (question.marks for question in obj.questions.all()),
            start=0,
        )


class QuizActivitySerializer(serializers.ModelSerializer):
    quiz = QuizConfigurationSerializer(source="quiz_configuration", read_only=True)
    placements = ActivityPlacementSerializer(many=True, read_only=True)

    class Meta:
        model = LearningActivity
        fields = [
            "id",
            "title",
            "slug",
            "description",
            "instructions",
            "activity_type",
            "publication_status",
            "available_from",
            "available_until",
            "due_at",
            "maximum_attempts",
            "completion_requirements",
            "quiz",
            "placements",
        ]


class QuizAnswerInputSerializer(serializers.Serializer):
    question_id = serializers.IntegerField(min_value=1)
    response = serializers.JSONField()


class QuizAttemptSerializer(serializers.ModelSerializer):
    answers = serializers.SerializerMethodField()
    questions = serializers.SerializerMethodField()

    class Meta:
        model = QuizAttempt
        fields = [
            "id",
            "attempt_number",
            "status",
            "question_order",
            "score",
            "maximum_marks",
            "passed",
            "started_at",
            "submitted_at",
            "time_spent_seconds",
            "answers",
            "questions",
            "answer_option_orders",
        ]

    def get_answers(self, obj):
        return [
            {
                "question_id": answer.question_id,
                "response": answer.response,
                "is_correct": answer.is_correct,
                "marks_awarded": answer.marks_awarded,
                "explanation": answer.question.explanation
                if obj.status == QuizAttempt.Status.SUBMITTED
                else "",
            }
            for answer in obj.answers.select_related("question").all()
        ]

    def get_questions(self, obj):
        question_map = {
            question.pk: question
            for question in obj.quiz.questions.all()
        }
        questions = [
            question_map[question_id]
            for question_id in obj.question_order
            if question_id in question_map
        ]
        serialized = QuizQuestionLearnerSerializer(
            questions, many=True, context=self.context
        ).data
        answer_orders = obj.answer_option_orders or {}
        for question_data in serialized:
            ordered_ids = answer_orders.get(str(question_data["id"]))
            if ordered_ids:
                option_map = {
                    option["id"]: option
                    for option in question_data["answer_options"]
                }
                question_data["answer_options"] = [
                    option_map[option_id]
                    for option_id in ordered_ids
                    if option_id in option_map
                ]
        return serialized


class ActivitySubmissionFileSerializer(serializers.ModelSerializer):
    download_url = serializers.SerializerMethodField()

    class Meta:
        model = SubmissionFile
        fields = ["id", "download_url", "original_name", "uploaded_at"]
        read_only_fields = ["id", "uploaded_at"]

    def get_download_url(self, obj):
        return reverse(
            "activity-submission-file-download",
            kwargs={"file_id": obj.pk},
        )


class ActivitySubmissionSerializer(serializers.ModelSerializer):
    files = ActivitySubmissionFileSerializer(many=True, read_only=True)
    learner_name = serializers.CharField(source="learner.get_username", read_only=True)

    class Meta:
        model = ActivitySubmission
        fields = [
            "id",
            "attempt_number",
            "submission_text",
            "repository_url",
            "status",
            "submitted_at",
            "feedback",
            "score",
            "graded_at",
            "time_spent_seconds",
            "created_at",
            "files",
            "learner_name",
        ]
        read_only_fields = [
            "id",
            "attempt_number",
            "status",
            "submitted_at",
            "feedback",
            "score",
            "graded_at",
            "created_at",
            "files",
            "learner_name",
        ]


class AssessmentComponentSerializer(serializers.ModelSerializer):
    activity_title = serializers.CharField(source="activity.title", read_only=True)
    activity_type = serializers.CharField(source="activity.activity_type", read_only=True)

    class Meta:
        model = AssessmentComponent
        fields = [
            "id",
            "activity",
            "activity_title",
            "activity_type",
            "weight_percent",
            "maximum_marks",
            "display_order",
            "required",
        ]
        read_only_fields = ["id", "activity_title", "activity_type"]

    def validate(self, attrs):
        maximum_marks = attrs.get(
            "maximum_marks",
            self.instance.maximum_marks if self.instance else Decimal("0"),
        )
        if maximum_marks < 0:
            raise serializers.ValidationError(
                {"maximum_marks": "Maximum marks cannot be negative."}
            )
        return attrs


class AssessmentSerializer(serializers.ModelSerializer):
    title = serializers.CharField(source="activity.title", read_only=True)
    description = serializers.CharField(source="activity.description", read_only=True)
    components = AssessmentComponentSerializer(many=True, read_only=True)
    learner_result = serializers.SerializerMethodField()

    class Meta:
        model = Assessment
        fields = [
            "id",
            "activity",
            "title",
            "description",
            "maximum_marks",
            "pass_mark",
            "components",
            "learner_result",
        ]

    def get_learner_result(self, obj):
        request = self.context.get("request")
        if request is None or not request.user.is_authenticated:
            return None
        user = request.user
        weighted_percent = 0
        available_weight = 0
        component_results = []
        for component in obj.components.select_related("activity").all():
            progress = ProgressRecord.objects.filter(
                learner=user,
                content_type__app_label="activities",
                content_type__model="learningactivity",
                object_id=component.activity_id,
            ).first()
            percent = float(progress.completion_percent) if progress else 0
            weighted_percent += percent * float(component.weight_percent) / 100
            available_weight += float(component.weight_percent)
            component_results.append(
                {
                    "activity_id": component.activity_id,
                    "title": component.activity.title,
                    "weight_percent": component.weight_percent,
                    "completion_percent": percent,
                    "score": progress.score if progress else None,
                    "maximum_score": progress.maximum_score if progress else None,
                }
            )
        return {
            "weighted_percent": round(weighted_percent, 2),
            "available_weight_percent": round(available_weight, 2),
            "components": component_results,
        }


class ProgressRecordSerializer(serializers.ModelSerializer):
    target_label = serializers.SerializerMethodField()
    target_type = serializers.SerializerMethodField()
    target_slug = serializers.SerializerMethodField()
    target_id = serializers.IntegerField(source="object_id", read_only=True)

    class Meta:
        model = ProgressRecord
        fields = [
            "id",
            "target_type",
            "target_id",
            "target_label",
            "target_slug",
            "status",
            "completion_percent",
            "attempts",
            "score",
            "maximum_score",
            "time_spent_seconds",
            "started_at",
            "completed_at",
            "updated_at",
        ]

    def get_target_label(self, obj):
        return str(obj.target) if obj.target else "Removed content"

    def get_target_type(self, obj):
        return obj.content_type.model

    def get_target_slug(self, obj):
        target = obj.target
        return getattr(target, "slug", None) if target else None


class LessonProgressActionSerializer(serializers.Serializer):
    action = serializers.ChoiceField(
        choices=["start", "complete", "time"],
        default="complete",
    )
    seconds = serializers.IntegerField(min_value=0, default=0)

    def validate(self, attrs):
        if attrs["action"] == "time" and attrs["seconds"] > 3600:
            raise serializers.ValidationError(
                {"seconds": "A single time update cannot exceed 3600 seconds."}
            )
        return attrs


class SubmissionGradeSerializer(serializers.Serializer):
    score = serializers.DecimalField(max_digits=8, decimal_places=2)
    feedback = serializers.CharField(required=False, allow_blank=True)


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True, trim_whitespace=False)


class CurrentUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = get_user_model()
        fields = ["id", "username", "first_name", "last_name", "email", "is_staff"]
        read_only_fields = fields
