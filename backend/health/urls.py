from django.urls import path

from .views import HealthView, ReadinessView

urlpatterns = [
    path('health/', HealthView.as_view(), name='health'),
    path('health/live/', HealthView.as_view(), name='health-live'),
    path('health/ready/', ReadinessView.as_view(), name='health-ready'),
]
