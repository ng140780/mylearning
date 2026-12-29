from decimal import Decimal

from django.contrib.contenttypes.models import ContentType
from django.db import transaction
from django.utils import timezone

from courses.models import Course, CourseSection, CourseTopic, Lesson
from pathways.models import LearningPathway, PathwayCourse
from programmes.models import AcademicProgramme, ProgrammeNode

from .models import (
    ActivityPlacement,
    Assessment,
    LearningActivity,
    ProgressRecord,
)


def get_progress(learner, target):
    content_type = ContentType.objects.get_for_model(target, for_concrete_model=False)
    record, _ = ProgressRecord.objects.get_or_create(
        learner=learner,
        content_type=content_type,
        object_id=target.pk,
    )
    return record


def set_progress(
    learner,
    target,
    *,
    percent=None,
    completed=False,
    score=None,
    maximum_score=None,
    attempts=None,
    seconds=0,
):
    """Upsert one learner's content state without mutating shared content."""
    record = get_progress(learner, target)
    now = timezone.now()
    if record.started_at is None:
        record.started_at = now
    if percent is not None:
        record.completion_percent = min(Decimal("100"), max(Decimal("0"), Decimal(percent)))
    if completed:
        record.completion_percent = Decimal("100")
    record.status = (
        ProgressRecord.Status.COMPLETED
        if record.completion_percent >= 100
        else ProgressRecord.Status.IN_PROGRESS
    )
    if record.status == ProgressRecord.Status.COMPLETED and record.completed_at is None:
        record.completed_at = now
    if record.status != ProgressRecord.Status.COMPLETED:
        record.completed_at = None
    if score is not None:
        record.score = score
    if maximum_score is not None:
        record.maximum_score = maximum_score
    if attempts is not None:
        record.attempts = attempts
    record.time_spent_seconds += max(0, seconds)
    record.save()
    return record


def _record_for(learner, target):
    content_type = ContentType.objects.get_for_model(target, for_concrete_model=False)
    return ProgressRecord.objects.filter(
        learner=learner,
        content_type=content_type,
        object_id=target.pk,
    ).first()


def _aggregate(learner, target, children):
    # Each child contributes once; assessment-specific weighting is calculated
    # separately because it follows explicit component percentages.
    records = [_record_for(learner, child) for child in children]
    percent_values = [
        record.completion_percent if record else Decimal("0")
        for record in records
    ]
    percent = (
        sum(percent_values, Decimal("0")) / len(percent_values)
        if percent_values
        else Decimal("0")
    )
    if not children:
        return None

    record = get_progress(learner, target)
    record.completion_percent = percent.quantize(Decimal("0.01"))
    record.status = (
        ProgressRecord.Status.COMPLETED
        if percent >= 100
        else ProgressRecord.Status.IN_PROGRESS
        if any(item is not None for item in records)
        else ProgressRecord.Status.NOT_STARTED
    )
    started_times = [item.started_at for item in records if item and item.started_at]
    record.started_at = min(started_times) if started_times else None
    record.completed_at = (
        timezone.now()
        if record.status == ProgressRecord.Status.COMPLETED
        else None
    )
    record.attempts = sum(item.attempts for item in records if item)
    record.time_spent_seconds = sum(
        item.time_spent_seconds for item in records if item
    )
    scored = [item for item in records if item and item.score is not None]
    record.score = (
        sum((item.score for item in scored), Decimal("0")) if scored else None
    )
    record.maximum_score = (
        sum(
            (item.maximum_score for item in scored if item.maximum_score is not None),
            Decimal("0"),
        )
        if scored
        else None
    )
    record.save()
    return record


def _required_activity_targets(parent_field, parent):
    placement_filter = {f"placements__{parent_field}_id": parent.pk}
    return list(
        LearningActivity.objects.filter(
            placements__required=True,
            publication_status=LearningActivity.PublicationStatus.PUBLISHED,
            **placement_filter,
        ).distinct()
    )


def _course_progress(learner, course):
    children = list(course.sections.order_by("display_order", "id"))
    children.extend(_required_activity_targets("course", course))
    return _aggregate(learner, course, children)


@transaction.atomic
def refresh_aggregate_progress(learner):
    """Rebuild topic-to-programme percentages from canonical child records."""
    topics = CourseTopic.objects.filter(
        lessons__publication_status=Lesson.PublicationStatus.PUBLISHED
    ).distinct()
    for topic in topics:
        lessons = list(
            Lesson.objects.filter(
                topic=topic,
                publication_status=Lesson.PublicationStatus.PUBLISHED,
            ).order_by("display_order", "id")
        )
        contributions = []
        for lesson in lessons:
            contributions.append(lesson)
            contributions.extend(_required_activity_targets("lesson", lesson))
        _aggregate(learner, topic, contributions)

    sections = CourseSection.objects.filter(topics__isnull=False).distinct()
    for section in sections:
        _aggregate(
            learner,
            section,
            list(section.topics.order_by("display_order", "id")),
        )

    courses = Course.objects.filter(
        publication_status=Course.PublicationStatus.PUBLISHED
    )
    for course in courses:
        _course_progress(learner, course)

    for pathway in LearningPathway.objects.filter(
        publication_status=LearningPathway.PublicationStatus.PUBLISHED
    ):
        course_links = list(
            PathwayCourse.objects.filter(pathway=pathway, required=True)
            .select_related("course")
            .order_by("display_order", "id")
        )
        _aggregate(learner, pathway, [link.course for link in course_links])

    for programme in AcademicProgramme.objects.all():
        def refresh_node(node):
            child_nodes = list(node.children.order_by("display_order", "id"))
            for child_node in child_nodes:
                refresh_node(child_node)
            children = child_nodes
            children.extend(
                link.course
                for link in node.course_links.select_related("course").order_by(
                    "display_order", "id"
                )
            )
            children.extend(_required_activity_targets("programme_node", node))
            _aggregate(learner, node, children)

        root_nodes = list(
            ProgrammeNode.objects.filter(
                programme=programme, parent__isnull=True
            ).order_by("display_order", "id")
        )
        for root_node in root_nodes:
            refresh_node(root_node)
        _aggregate(learner, programme, root_nodes)


def refresh_assessment_progress(learner):
    """Calculate configured weighted results from component activity records."""
    for assessment in Assessment.objects.select_related("activity").prefetch_related(
        "components__activity"
    ):
        components = list(assessment.components.all())
        if not components:
            continue
        scores = []
        required_complete = True
        attempts = 0
        seconds = 0
        for component in components:
            component_record = _record_for(learner, component.activity)
            weight = component.weight_percent
            component_maximum = (
                component.maximum_marks or
                (component_record.maximum_score if component_record else None)
            )
            if component_record and component_maximum:
                ratio = component_record.score or Decimal("0")
                ratio /= component_maximum
                scores.append(ratio * weight)
            else:
                scores.append(Decimal("0"))
            attempts += component_record.attempts if component_record else 0
            seconds += component_record.time_spent_seconds if component_record else 0
            if component.required and (
                component_record is None
                or component_record.status != ProgressRecord.Status.COMPLETED
            ):
                required_complete = False
        weighted_percent = sum(scores, Decimal("0"))
        wrapper = assessment.activity
        must_pass = wrapper.completion_requirements.get("must_pass", False)
        passed = weighted_percent >= (
            assessment.pass_mark / assessment.maximum_marks * 100
            if assessment.maximum_marks
            else Decimal("0")
        )
        completed = required_complete and (passed or not must_pass)
        set_progress(
            learner,
            wrapper,
            percent=Decimal("100") if completed else weighted_percent,
            completed=completed,
            score=(
                weighted_percent / 100 * assessment.maximum_marks
            ).quantize(Decimal("0.01")),
            maximum_score=assessment.maximum_marks,
            attempts=attempts,
            seconds=seconds,
        )


def refresh_all_progress(learner):
    """Refresh direct activity results and their course/pathway/programme rollups."""
    refresh_aggregate_progress(learner)
    refresh_assessment_progress(learner)
    # Assessment wrapper progress may itself be placed in a course or programme.
    refresh_aggregate_progress(learner)
