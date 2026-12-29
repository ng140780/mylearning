from django.urls import path

from .auth_views import (
    CurrentUserView,
    SessionLoginView,
    csrf_token,
    session_logout,
)

urlpatterns = [
    path("csrf/", csrf_token, name="csrf-token"),
    path("login/", SessionLoginView.as_view(), name="session-login"),
    path("logout/", session_logout, name="session-logout"),
    path("me/", CurrentUserView.as_view(), name="current-user"),
]
