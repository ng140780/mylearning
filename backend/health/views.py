import logging

from django.db import DatabaseError, connection
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

logger = logging.getLogger(__name__)


class HealthView(APIView):
    """Liveness probe; it does not depend on database availability."""

    permission_classes = [AllowAny]

    def get(self, request):
        return Response(
            {
                'status': 'ok',
                'service': 'mylearning-backend',
            }
        )


class ReadinessView(APIView):
    """Readiness probe for the application and its required PostgreSQL database."""

    permission_classes = [AllowAny]

    def get(self, request):
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
        except DatabaseError:
            logger.exception("MyLearning readiness check could not reach PostgreSQL.")
            return Response(
                {
                    "status": "unavailable",
                    "service": "mylearning-backend",
                    "database": "unavailable",
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        return Response(
            {
                "status": "ok",
                "service": "mylearning-backend",
                "database": "ok",
            }
        )
