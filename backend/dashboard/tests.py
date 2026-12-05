import base64
from datetime import date, timedelta
from email import message_from_bytes
from email import policy
from types import SimpleNamespace
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from dashboard.models import JobApplication
from portfolio.models import ContactMessage, Project


class DashboardTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.staff_user = user_model.objects.create_user(
            username="dashboard-staff",
            password="test-password",
            is_staff=True,
        )
        self.client.force_login(self.staff_user)

    def test_dashboard_requires_staff_login(self):
        self.client.logout()

        response = self.client.get(reverse("dashboard:home"))

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/admin/login/?next=/dashboard/")

    def test_gmail_section_explains_missing_oauth_configuration(self):
        with override_settings(
            GOOGLE_OAUTH_CLIENT_ID="",
            GOOGLE_OAUTH_CLIENT_SECRET="",
        ):
            response = self.client.get(reverse("dashboard:gmail_home"))

        self.assertContains(response, "Finish Gmail setup")
        self.assertContains(response, "GOOGLE_OAUTH_CLIENT_ID")
        self.assertContains(response, "GOOGLE_OAUTH_CLIENT_SECRET")

    def test_gmail_connect_redirects_to_google_and_saves_oauth_state(self):
        google_url = "https://accounts.google.com/o/oauth2/auth?state=test-state"
        with patch("dashboard.views.create_oauth_flow") as mock_flow:
            mock_flow.return_value.authorization_url.return_value = (
                google_url,
                "test-state",
            )
            with override_settings(
                GOOGLE_OAUTH_CLIENT_ID="client-id",
                GOOGLE_OAUTH_CLIENT_SECRET="client-secret",
            ):
                response = self.client.get(reverse("dashboard:gmail_connect"))

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], google_url)
        self.assertEqual(self.client.session["gmail_oauth_state"], "test-state")

    def test_gmail_callback_saves_only_session_credentials(self):
        session = self.client.session
        session["gmail_oauth_state"] = "expected-state"
        session.save()
        credentials = SimpleNamespace(
            token="temporary-access-token",
            expiry=timezone.now() + timedelta(hours=1),
        )

        with override_settings(
            GOOGLE_OAUTH_CLIENT_ID="client-id",
            GOOGLE_OAUTH_CLIENT_SECRET="client-secret",
        ):
            with (
                patch("dashboard.views.create_oauth_flow") as create_flow,
                patch(
                    "dashboard.views.gmail_api_request",
                    return_value={"emailAddress": "akash@example.com"},
                ),
            ):
                create_flow.return_value.credentials = credentials
                response = self.client.get(
                    reverse("dashboard:gmail_callback"),
                    {"code": "authorization-code", "state": "expected-state"},
                )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], reverse("dashboard:gmail_inbox"))
        self.assertEqual(self.client.session["gmail_account"], "akash@example.com")
        self.assertEqual(
            self.client.session["gmail_credentials"]["access_token"],
            "temporary-access-token",
        )
        self.assertNotIn("gmail_oauth_state", self.client.session)

    def test_gmail_callback_rejects_state_mismatch(self):
        session = self.client.session
        session["gmail_oauth_state"] = "expected-state"
        session.save()

        response = self.client.get(
            reverse("dashboard:gmail_callback"),
            {"code": "authorization-code", "state": "wrong-state"},
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], reverse("dashboard:gmail_home"))
        self.assertNotIn("gmail_credentials", self.client.session)

    def test_returning_to_gmail_section_requires_google_sign_in_again(self):
        session = self.client.session
        session["gmail_credentials"] = {
            "access_token": "old-token",
            "expiry": (timezone.now() + timedelta(hours=1)).isoformat(),
        }
        session["gmail_account"] = "akash@example.com"
        session.save()

        with override_settings(
            GOOGLE_OAUTH_CLIENT_ID="client-id",
            GOOGLE_OAUTH_CLIENT_SECRET="client-secret",
        ):
            response = self.client.get(reverse("dashboard:gmail_home"))

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], reverse("dashboard:gmail_connect"))
        self.assertNotIn("gmail_credentials", self.client.session)

    def test_gmail_inbox_lists_messages_from_authorized_session(self):
        session = self.client.session
        session["gmail_credentials"] = {
            "access_token": "test-token",
            "expiry": (timezone.now() + timedelta(hours=1)).isoformat(),
        }
        session["gmail_account"] = "akash@example.com"
        session.save()

        with override_settings(
            GOOGLE_OAUTH_CLIENT_ID="client-id",
            GOOGLE_OAUTH_CLIENT_SECRET="client-secret",
        ):
            with patch(
                "dashboard.views.gmail_api_request",
                side_effect=[
                    {"messages": [{"id": "message123"}]},
                    {
                        "payload": {
                            "headers": [
                                {"name": "From", "value": "Avery Example <avery@example.com>"},
                                {"name": "Subject", "value": "Interview details"},
                                {"name": "Date", "value": "Fri, 04 Dec 2026 10:00:00 +0000"},
                            ]
                        },
                        "snippet": "The interview is scheduled.",
                    },
                ],
            ):
                response = self.client.get(reverse("dashboard:gmail_inbox"))

        self.assertContains(response, "Avery Example")
        self.assertContains(response, "Interview details")
        self.assertContains(response, "The interview is scheduled.")

    def test_gmail_message_detail_renders_body_and_reply_action(self):
        session = self.client.session
        session["gmail_credentials"] = {
            "access_token": "test-token",
            "expiry": (timezone.now() + timedelta(hours=1)).isoformat(),
        }
        session["gmail_account"] = "akash@example.com"
        session.save()
        encoded_body = base64.urlsafe_b64encode(
            b"<p>Hello from email</p><script>doNotRun()</script>"
        ).decode("ascii").rstrip("=")

        with override_settings(
            GOOGLE_OAUTH_CLIENT_ID="client-id",
            GOOGLE_OAUTH_CLIENT_SECRET="client-secret",
        ):
            with patch(
                "dashboard.views.gmail_api_request",
                return_value={
                    "threadId": "thread123",
                    "labelIds": ["INBOX"],
                    "snippet": "Hello from email",
                    "payload": {
                        "mimeType": "text/html",
                        "body": {"data": encoded_body},
                        "headers": [
                            {"name": "From", "value": "Avery Example <avery@example.com>"},
                            {"name": "To", "value": "akash@example.com"},
                            {"name": "Subject", "value": "Project inquiry"},
                            {"name": "Message-ID", "value": "<mail@example.com>"},
                        ],
                    },
                },
            ):
                response = self.client.get(
                    reverse(
                        "dashboard:gmail_message_detail",
                        args=["message123"],
                    )
                )

        self.assertContains(response, "Hello from email")
        self.assertNotContains(response, "doNotRun()")
        self.assertContains(response, "Reply")
        self.assertContains(response, "Back to Inbox")

    def test_gmail_compose_sends_email(self):
        session = self.client.session
        session["gmail_credentials"] = {
            "access_token": "test-token",
            "expiry": (timezone.now() + timedelta(hours=1)).isoformat(),
        }
        session["gmail_account"] = "akash@example.com"
        session.save()

        with override_settings(
            GOOGLE_OAUTH_CLIENT_ID="client-id",
            GOOGLE_OAUTH_CLIENT_SECRET="client-secret",
        ):
            with patch("dashboard.views.gmail_api_request") as gmail_api:
                response = self.client.post(
                    reverse("dashboard:gmail_compose"),
                    {
                        "recipient": "recipient@example.com",
                        "subject": "Hello from the dashboard",
                        "body": "This is a test email.",
                        "thread_id": "",
                        "in_reply_to": "",
                        "references": "",
                    },
                )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], reverse("dashboard:gmail_sent"))
        raw_message = gmail_api.call_args.kwargs["payload"]["raw"]
        decoded = base64.urlsafe_b64decode(raw_message + "=" * (-len(raw_message) % 4))
        email_message = message_from_bytes(decoded, policy=policy.default)
        self.assertEqual(email_message["To"], "recipient@example.com")
        self.assertEqual(email_message["Subject"], "Hello from the dashboard")
        self.assertIn("This is a test email.", email_message.get_content())

    def test_gmail_compose_rejects_header_injection(self):
        session = self.client.session
        session["gmail_credentials"] = {
            "access_token": "test-token",
            "expiry": (timezone.now() + timedelta(hours=1)).isoformat(),
        }
        session["gmail_account"] = "akash@example.com"
        session.save()

        with override_settings(
            GOOGLE_OAUTH_CLIENT_ID="client-id",
            GOOGLE_OAUTH_CLIENT_SECRET="client-secret",
        ):
            with patch("dashboard.views.gmail_api_request") as gmail_api:
                response = self.client.post(
                    reverse("dashboard:gmail_compose"),
                    {
                        "recipient": "recipient@example.com",
                        "subject": "Hello\r\nBcc: other@example.com",
                        "body": "Message body",
                        "thread_id": "",
                        "in_reply_to": "",
                        "references": "",
                    },
                )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Line breaks are not allowed in email headers.")
        gmail_api.assert_not_called()

    def test_staff_can_view_dashboard_overview(self):
        JobApplication.objects.create(
            company_name="Example Technologies",
            job_title="Python Developer",
            applied_date=date(2026, 12, 4),
            status=JobApplication.Status.INTERVIEW,
        )

        response = self.client.get(reverse("dashboard:home"))

        self.assertContains(response, "Dashboard")
        self.assertContains(response, "Contact messages")
        self.assertContains(response, "Job applications")
        self.assertContains(response, reverse("dashboard:job_application_list"))
        self.assertContains(response, 'class="application-overview-table"')
        self.assertContains(response, "Company / Position")
        self.assertContains(response, "Python Developer")
        self.assertContains(response, "Interview")

    def test_dashboard_shows_all_messages_without_view_actions(self):
        for index in range(7):
            ContactMessage.objects.create(
                name=f"Visitor {index}",
                email=f"visitor{index}@example.com",
                subject=f"Subject {index}",
                message=f"Message body {index}",
            )

        response = self.client.get(reverse("dashboard:home"))

        self.assertEqual(response.content.count(b'class="message-view-button"'), 0)
        self.assertContains(response, "<th scope=\"col\">Name</th>")
        self.assertContains(response, "<th scope=\"col\">Subject</th>")
        self.assertContains(response, "<th scope=\"col\">Email ID</th>")
        self.assertContains(response, "Visitor 6")
        self.assertContains(response, "Subject 6")
        self.assertContains(response, "visitor6@example.com")

    def test_staff_can_create_a_project(self):
        response = self.client.post(
            reverse("dashboard:project_create"),
            {
                "name": "Dashboard project",
                "description": "A project created from the dashboard.",
                "project_link": "https://example.com/",
                "start_date": "2026-01-15",
                "end_date": "",
                "technologies": '["Python", "Django"]',
                "featured": "on",
            },
        )

        self.assertRedirects(response, reverse("dashboard:project_list"))
        project = Project.objects.get(name="Dashboard project")
        self.assertEqual(project.technologies, ["Python", "Django"])
        self.assertTrue(project.featured)

    def test_staff_can_manage_job_applications(self):
        create_response = self.client.post(
            reverse("dashboard:job_application_create"),
            {
                "company_name": "Example Technologies",
                "job_title": "Python Developer",
                "applied_date": "2026-12-01",
                "status": JobApplication.Status.RESPONSE_RECEIVED,
                "response_details": "HR requested an introductory call.",
                "hr_name": "Taylor Recruiter",
                "hr_phone": "+1 555 0100",
                "hr_email": "taylor@example.com",
                "job_posting_url": "https://example.com/jobs/123",
                "notes": "Follow up next week.",
            },
        )

        self.assertRedirects(
            create_response,
            reverse("dashboard:job_application_list"),
        )
        application = JobApplication.objects.get(company_name="Example Technologies")
        self.assertEqual(application.applied_date, date(2026, 12, 1))
        self.assertEqual(application.hr_email, "taylor@example.com")
        self.assertContains(
            self.client.get(reverse("dashboard:job_application_list")),
            "HR requested an introductory call.",
        )

        update_response = self.client.post(
            reverse("dashboard:job_application_update", args=[application.pk]),
            {
                "company_name": "Example Technologies",
                "job_title": "Senior Python Developer",
                "applied_date": "2026-12-01",
                "status": JobApplication.Status.INTERVIEW,
                "response_details": "Technical interview scheduled.",
                "hr_name": "Taylor Recruiter",
                "hr_phone": "+1 555 0100",
                "hr_email": "taylor@example.com",
                "job_posting_url": "https://example.com/jobs/123",
                "notes": "Prepare for the interview.",
            },
        )

        self.assertRedirects(
            update_response,
            reverse("dashboard:job_application_list"),
        )
        application.refresh_from_db()
        self.assertEqual(application.job_title, "Senior Python Developer")
        self.assertEqual(application.status, JobApplication.Status.INTERVIEW)
        self.assertEqual(application.response_details, "Technical interview scheduled.")

        delete_url = reverse("dashboard:job_application_delete", args=[application.pk])
        self.assertContains(self.client.get(delete_url), "Delete job application")
        delete_response = self.client.post(delete_url)
        self.assertRedirects(delete_response, reverse("dashboard:job_application_list"))
        self.assertFalse(JobApplication.objects.filter(pk=application.pk).exists())

    def test_project_form_rejects_end_date_before_start_date(self):
        response = self.client.post(
            reverse("dashboard:project_create"),
            {
                "name": "Invalid dates",
                "description": "End date must follow start date.",
                "project_link": "",
                "start_date": "2026-03-01",
                "end_date": "2026-02-01",
                "technologies": "[]",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "End date cannot be before the start date.")
        self.assertFalse(Project.objects.filter(name="Invalid dates").exists())

    def test_staff_can_review_contact_messages(self):
        contact_message = ContactMessage.objects.create(
            name="Visitor",
            email="visitor@example.com",
            subject="Project inquiry",
            message="I would like to discuss a project.",
        )

        list_response = self.client.get(reverse("dashboard:message_list"))
        detail_response = self.client.get(
            reverse("dashboard:message_detail", args=[contact_message.pk])
        )

        self.assertContains(list_response, "Project inquiry")
        self.assertContains(list_response, 'class="message-view-button"')
        self.assertContains(list_response, 'title="View message"')
        self.assertContains(list_response, 'id="message-search"')
        self.assertContains(list_response, "Search by name, email, subject, or date")
        self.assertContains(list_response, 'data-message-search-date="')
        self.assertContains(list_response, 'data-message-content="I would like to discuss a project."')
        self.assertContains(list_response, 'id="message-dialog"')
        self.assertContains(list_response, 'aria-label="Close message details"')
        self.assertContains(detail_response, "I would like to discuss a project.")

    def test_project_deletion_requires_confirmation_and_post(self):
        project = Project.objects.create(
            name="Delete safely",
            description="A project used to test confirmation.",
            start_date=date(2026, 1, 1),
            technologies=[],
        )
        delete_url = reverse("dashboard:project_delete", args=[project.pk])

        confirmation = self.client.get(delete_url)
        self.assertContains(confirmation, "Delete project")
        self.assertTrue(Project.objects.filter(pk=project.pk).exists())

        response = self.client.post(delete_url)
        self.assertRedirects(response, reverse("dashboard:project_list"))
        self.assertFalse(Project.objects.filter(pk=project.pk).exists())
