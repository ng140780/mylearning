from rest_framework.permissions import SAFE_METHODS, BasePermission


class PublicReadStaffWrite(BasePermission):
    """Keep published catalogues public while restricting content changes to staff."""

    def has_permission(self, request, view):
        return request.method in SAFE_METHODS or bool(
            request.user and request.user.is_staff
        )
