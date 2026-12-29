from django.core.exceptions import ValidationError as DjangoValidationError
from django.utils.text import slugify
from rest_framework import serializers

from courses.models import Course
from courses.serializers import CourseListSerializer

from activities.serializers import visible_activity_placements

from .models import AcademicProgramme, ProgrammeNode, ProgrammeNodeCourse


class ProgrammeNodeCourseSerializer(serializers.ModelSerializer):
    course = CourseListSerializer(read_only=True)
    course_id = serializers.PrimaryKeyRelatedField(
        source="course",
        queryset=Course.objects.filter(
            publication_status=Course.PublicationStatus.PUBLISHED
        ),
        write_only=True,
    )

    class Meta:
        model = ProgrammeNodeCourse
        fields = ["id", "course", "course_id", "display_order"]
        read_only_fields = ["id"]


class ProgrammeNodeTreeSerializer(serializers.ModelSerializer):
    children = serializers.SerializerMethodField()
    courses = serializers.SerializerMethodField()
    activities = serializers.SerializerMethodField()

    class Meta:
        model = ProgrammeNode
        fields = [
            "id",
            "parent",
            "title",
            "node_type",
            "description",
            "display_order",
            "children",
            "courses",
            "activities",
        ]

    def get_children(self, obj):
        children_by_parent = self.context.get("_programme_children_by_parent")
        children = (
            children_by_parent.get(obj.pk, [])
            if children_by_parent is not None
            else obj.children.all()
        )
        return ProgrammeNodeTreeSerializer(
            children, many=True, context=self.context
        ).data

    def get_courses(self, obj):
        links = list(obj.course_links.all())
        request = self.context.get("request")
        if request is None or not request.user.is_staff:
            links = [
                link
                for link in links
                if link.course.publication_status
                == Course.PublicationStatus.PUBLISHED
            ]
        return ProgrammeNodeCourseSerializer(
            links,
            many=True,
            context=self.context,
        ).data

    def get_activities(self, obj):
        return visible_activity_placements(obj, self.context)


class AcademicProgrammeListSerializer(serializers.ModelSerializer):
    node_count = serializers.IntegerField(read_only=True)
    course_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = AcademicProgramme
        fields = [
            "id",
            "title",
            "slug",
            "description",
            "qualification_type",
            "learning_objectives",
            "duration",
            "publication_status",
            "node_count",
            "course_count",
            "created_at",
            "updated_at",
        ]


class AcademicProgrammeDetailSerializer(AcademicProgrammeListSerializer):
    structure = serializers.SerializerMethodField()

    class Meta(AcademicProgrammeListSerializer.Meta):
        fields = AcademicProgrammeListSerializer.Meta.fields + ["structure"]

    def get_structure(self, obj):
        nodes = list(
            obj.nodes.select_related("parent")
            .prefetch_related(
            "course_links__course",
                "activity_placements__activity__assessment",
            )
            .order_by("display_order", "id")
        )
        children_by_parent = {}
        for node in nodes:
            children_by_parent.setdefault(node.parent_id, []).append(node)
        return ProgrammeNodeTreeSerializer(
            children_by_parent.get(None, []),
            many=True,
            context={
                **self.context,
                "_programme_children_by_parent": children_by_parent,
            },
        ).data


class AcademicProgrammeWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = AcademicProgramme
        fields = [
            "title",
            "slug",
            "description",
            "qualification_type",
            "learning_objectives",
            "duration",
            "publication_status",
        ]
        extra_kwargs = {"slug": {"required": False, "allow_blank": True}}

    def validate_qualification_type(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Qualification type is required.")
        return value

    def validate_learning_objectives(self, value):
        if not isinstance(value, list) or not all(
            isinstance(item, str) and item.strip() for item in value
        ):
            raise serializers.ValidationError(
                "Learning objectives must be a list of non-empty strings."
            )
        return value

    def create(self, validated_data):
        if not validated_data.get("slug"):
            validated_data["slug"] = slugify(validated_data["title"])
        if not validated_data["slug"]:
            raise serializers.ValidationError(
                {"slug": "A slug could not be generated from this programme title."}
            )
        if AcademicProgramme.objects.filter(slug=validated_data["slug"]).exists():
            raise serializers.ValidationError(
                {"slug": "A programme with this slug already exists."}
            )
        return super().create(validated_data)

    def update(self, instance, validated_data):
        return super().update(instance, validated_data)


class ProgrammeNodeSerializer(serializers.ModelSerializer):
    programme_id = serializers.PrimaryKeyRelatedField(
        source="programme", queryset=AcademicProgramme.objects.all(), write_only=True
    )
    parent_id = serializers.PrimaryKeyRelatedField(
        source="parent",
        queryset=ProgrammeNode.objects.all(),
        required=False,
        allow_null=True,
        write_only=True,
    )
    course_links = ProgrammeNodeCourseSerializer(many=True, read_only=True)
    activities = serializers.SerializerMethodField()

    class Meta:
        model = ProgrammeNode
        fields = [
            "id",
            "programme_id",
            "parent_id",
            "title",
            "node_type",
            "description",
            "display_order",
            "course_links",
            "activities",
        ]
        read_only_fields = ["id"]

    def validate(self, attrs):
        instance = self.instance
        programme = attrs.get("programme", instance.programme if instance else None)
        parent = attrs.get("parent", instance.parent if instance else None)
        if parent:
            if programme and parent.programme_id != programme.id:
                raise serializers.ValidationError(
                    {"parent_id": "Parent must belong to this programme."}
                )
            ancestor = parent
            visited = set()
            while ancestor:
                if ancestor.pk in visited:
                    raise serializers.ValidationError(
                        {"parent_id": "The existing programme tree contains a cycle."}
                    )
                visited.add(ancestor.pk)
                if instance and ancestor.pk == instance.pk:
                    raise serializers.ValidationError(
                        {"parent_id": "A node cannot be nested inside itself or a descendant."}
                    )
                ancestor = ancestor.parent
        if attrs.get("display_order", 0) < 0:
            raise serializers.ValidationError(
                {"display_order": "Display order cannot be negative."}
            )
        return attrs

    def get_activities(self, obj):
        return visible_activity_placements(obj, self.context)

    def create(self, validated_data):
        instance = ProgrammeNode(**validated_data)
        try:
            instance.full_clean()
        except DjangoValidationError as error:
            raise serializers.ValidationError(error.message_dict) from error
        instance.save()
        return instance

    def update(self, instance, validated_data):
        new_parent = validated_data.pop("parent", instance.parent)
        new_programme = validated_data.pop("programme", instance.programme)
        requested_order = validated_data.pop("display_order", instance.display_order)
        parent_changed = new_parent != instance.parent
        order_changed = requested_order != instance.display_order
        if new_programme != instance.programme:
            raise serializers.ValidationError(
                {"programme_id": "A node cannot be moved to another programme."}
            )
        instance.programme = new_programme
        for field, value in validated_data.items():
            setattr(instance, field, value)
        try:
            instance.clean()
        except DjangoValidationError as error:
            raise serializers.ValidationError(error.message_dict) from error

        if parent_changed or order_changed:
            from .services import move_node

            try:
                move_node(instance, new_parent, requested_order)
            except ValueError as error:
                raise serializers.ValidationError({"parent_id": str(error)}) from error
        else:
            instance.save()
        return instance
