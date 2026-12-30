from django.urls import path

from .views import AdministrationDashboardView


urlpatterns = [
    path("dashboard/", AdministrationDashboardView.as_view(), name="authoring-dashboard"),
]
