from django.conf import settings
from django.contrib.auth import get_user_model, login


class LocalDevelopmentAutoLoginMiddleware:
    """Log in a fixed local owner account only in development mode.

    This is intentionally backend-only and disabled outside DEBUG. It keeps
    the personal local application usable without a login screen while Django
    still owns permissions and the data model remains ready for multiple users.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if (
            settings.DEBUG
            and getattr(settings, "AUTO_LOGIN", False)
            and not request.user.is_authenticated
        ):
            username = getattr(
                settings,
                "AUTO_LOGIN_USERNAME",
                "mylearning-owner",
            )
            user_model = get_user_model()
            user, _created = user_model.objects.get_or_create(
                username=username,
                defaults={
                    "first_name": "MyLearning",
                    "last_name": "Owner",
                    "is_staff": True,
                    "is_superuser": True,
                    "is_active": True,
                },
            )
            if not user.is_active or not user.is_staff or not user.is_superuser:
                user.is_active = True
                user.is_staff = True
                user.is_superuser = True
                user.save(
                    update_fields=["is_active", "is_staff", "is_superuser"],
                )
            login(request, user)

        return self.get_response(request)
