from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .content import PORTFOLIO
from .models import Project
from .serializers import ContactMessageSerializer


class PortfolioView(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        content = {
            **PORTFOLIO,
            "projects": [
                {
                    "name": project.name,
                    "description": project.description,
                    "tags": project.technologies,
                    "url": project.project_link,
                    "featured": project.featured,
                }
                for project in Project.objects.all()
            ],
        }
        return Response(content)


class ContactView(APIView):
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        serializer = ContactMessageSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"message": "Please correct the highlighted fields.", "errors": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer.save()
        return Response(
            {"message": "Thanks for reaching out. Your message has been received."},
            status=status.HTTP_201_CREATED,
        )
