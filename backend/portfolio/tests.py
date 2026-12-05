from django.test import TestCase
from rest_framework.test import APIClient

from .models import ContactMessage, Project


class PortfolioApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_portfolio_endpoint_returns_content(self):
        response = self.client.get("/api/portfolio/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("projects", response.data)
        self.assertIn("profile", response.data)
        self.assertEqual(response.data["profile"]["phone"], "8888120866")

    def test_portfolio_endpoint_returns_projects_from_database(self):
        project = Project.objects.create(
            name="Sample project",
            description="A project description.",
            project_link="https://example.com/",
            technologies=["Django", "Python"],
            featured=True,
        )

        response = self.client.get("/api/portfolio/")
        result = next(item for item in response.data["projects"] if item["name"] == project.name)

        self.assertEqual(result["url"], project.project_link)
        self.assertEqual(result["tags"], project.technologies)
        self.assertTrue(result["featured"])

    def test_seeded_client_projects_use_their_supplied_links(self):
        response = self.client.get("/api/portfolio/")
        projects = {project["name"]: project["url"] for project in response.data["projects"]}

        self.assertEqual(projects["PrecisionCare"], "https://precisioncare.com/")
        self.assertEqual(
            projects["Gabrial Demo"],
            "https://www.gabrieldemo.org/learning/guest",
        )
        self.assertEqual(projects["Catch"], "https://app.usecatch.com/")

    def test_contact_endpoint_saves_valid_message(self):
        response = self.client.post(
            "/api/contact/",
            {
                "name": "Akash",
                "email": "akash@example.com",
                "subject": "Hello",
                "message": "I would like to discuss a project.",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        saved_message = ContactMessage.objects.get()
        self.assertEqual(saved_message.name, "Akash")
        self.assertEqual(saved_message.email, "akash@example.com")
        self.assertEqual(saved_message.subject, "Hello")
        self.assertEqual(saved_message.message, "I would like to discuss a project.")

    def test_contact_endpoint_returns_field_errors_for_invalid_data(self):
        response = self.client.post(
            "/api/contact/",
            {"name": " ", "email": "not-an-email", "subject": "", "message": "short"},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("errors", response.data)
        self.assertEqual(ContactMessage.objects.count(), 0)
