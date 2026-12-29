from rest_framework.permissions import BasePermission, SAFE_METHODS


class PublishedActivityReadOnly(BasePermission):
    """Public users may read released content; only staff may author it."""

    def has_permission(self, request, view):
        return request.method in SAFE_METHODS or bool(
            request.user and request.user.is_staff
        )

    def has_object_permission(self, request, view, obj):
        if request.method not in SAFE_METHODS:
            return bool(request.user and request.user.is_staff)
        if request.user and request.user.is_staff:
            return True
        return obj.publication_status == "published"
