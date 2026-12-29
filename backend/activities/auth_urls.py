from django.urls import path

from .auth_views import CurrentUserView, csrf_token, session_login, session_logout

urlpatterns = [
    path("csrf/", csrf_token, name="csrf-token"),
    path("login/", session_login, name="session-login"),
    path("logout/", session_logout, name="session-logout"),
    path("me/", CurrentUserView.as_view(), name="current-user"),
]
