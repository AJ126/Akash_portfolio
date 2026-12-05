import base64
import logging
from email.message import EmailMessage
from email.utils import parseaddr
from secrets import compare_digest
from urllib.parse import quote, urlencode

from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import logout
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_POST
from oauthlib.oauth2 import OAuth2Error
from requests.exceptions import RequestException

from portfolio.models import ContactMessage, Project

from .forms import GmailComposeForm, JobApplicationForm, ProjectForm
from .gmail import (
    create_oauth_flow,
    credentials_from_session,
    credentials_to_session,
    gmail_api_request,
    gmail_is_configured,
    message_body,
    message_headers,
)
from .models import JobApplication

logger = logging.getLogger(__name__)


@staff_member_required(login_url="/admin/login/")
def home(request):
    context = {
        "project_count": Project.objects.count(),
        "message_count": ContactMessage.objects.count(),
        "application_count": JobApplication.objects.count(),
        "recent_projects": Project.objects.all()[:5],
        "recent_messages": ContactMessage.objects.all(),
        "recent_applications": JobApplication.objects.all()[:5],
    }
    return render(request, "dashboard/home.html", context)


@staff_member_required(login_url="/admin/login/")
def project_list(request):
    return render(
        request,
        "dashboard/project_list.html",
        {"projects": Project.objects.all()},
    )


@staff_member_required(login_url="/admin/login/")
def project_create(request):
    form = ProjectForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        project = form.save()
        messages.success(request, f"{project.name} was added.")
        return redirect("dashboard:project_list")
    return render(
        request,
        "dashboard/project_form.html",
        {"form": form, "page_title": "Add project"},
    )


@staff_member_required(login_url="/admin/login/")
def project_update(request, pk):
    project = get_object_or_404(Project, pk=pk)
    form = ProjectForm(request.POST or None, instance=project)
    if request.method == "POST" and form.is_valid():
        project = form.save()
        messages.success(request, f"{project.name} was updated.")
        return redirect("dashboard:project_list")
    return render(
        request,
        "dashboard/project_form.html",
        {"form": form, "page_title": f"Edit {project.name}"},
    )


@staff_member_required(login_url="/admin/login/")
@require_http_methods(["GET", "POST"])
def project_delete(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if request.method == "POST":
        name = project.name
        project.delete()
        messages.success(request, f"{name} was deleted.")
        return redirect("dashboard:project_list")
    return render(request, "dashboard/project_confirm_delete.html", {"project": project})


@staff_member_required(login_url="/admin/login/")
def job_application_list(request):
    return render(
        request,
        "dashboard/job_application_list.html",
        {"applications": JobApplication.objects.all()},
    )


@staff_member_required(login_url="/admin/login/")
def job_application_create(request):
    form = JobApplicationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        application = form.save()
        messages.success(request, f"Application to {application.company_name} was added.")
        return redirect("dashboard:job_application_list")
    return render(
        request,
        "dashboard/job_application_form.html",
        {"form": form, "page_title": "Add job application"},
    )


@staff_member_required(login_url="/admin/login/")
def job_application_update(request, pk):
    application = get_object_or_404(JobApplication, pk=pk)
    form = JobApplicationForm(request.POST or None, instance=application)
    if request.method == "POST" and form.is_valid():
        application = form.save()
        messages.success(
            request,
            f"Application to {application.company_name} was updated.",
        )
        return redirect("dashboard:job_application_list")
    return render(
        request,
        "dashboard/job_application_form.html",
        {"form": form, "page_title": f"Edit {application.company_name} application"},
    )


@staff_member_required(login_url="/admin/login/")
@require_http_methods(["GET", "POST"])
def job_application_delete(request, pk):
    application = get_object_or_404(JobApplication, pk=pk)
    if request.method == "POST":
        company_name = application.company_name
        application.delete()
        messages.success(request, f"Application to {company_name} was deleted.")
        return redirect("dashboard:job_application_list")
    return render(
        request,
        "dashboard/job_application_confirm_delete.html",
        {"application": application},
    )


@staff_member_required(login_url="/admin/login/")
def message_list(request):
    return render(
        request,
        "dashboard/message_list.html",
        {"contact_messages": ContactMessage.objects.all()},
    )


@staff_member_required(login_url="/admin/login/")
def message_detail(request, pk):
    contact_message = get_object_or_404(ContactMessage, pk=pk)
    return render(
        request,
        "dashboard/message_detail.html",
        {"contact_message": contact_message},
    )


@staff_member_required(login_url="/admin/login/")
@never_cache
def gmail_home(request):
    if not gmail_is_configured():
        return render(
            request,
            "dashboard/gmail_home.html",
            {"oauth_configured": False},
        )

    credentials = _gmail_credentials(request)
    if credentials:
        _clear_gmail_session(request)
        return redirect("dashboard:gmail_connect")
    return render(
        request,
        "dashboard/gmail_home.html",
        {
            "oauth_configured": True,
            "gmail_account": request.session.get("gmail_account"),
        },
    )


@staff_member_required(login_url="/admin/login/")
@never_cache
def gmail_connect(request):
    if not gmail_is_configured():
        messages.error(request, "Configure the Google OAuth environment variables first.")
        return redirect("dashboard:gmail_home")

    _clear_gmail_session(request)
    try:
        flow = create_oauth_flow()
        authorization_url, state = flow.authorization_url(
            access_type="online",
            include_granted_scopes="true",
            prompt="select_account",
        )
    except ValueError:
        logger.exception("Invalid Google OAuth client configuration.")
        messages.error(request, "The Google OAuth client configuration is invalid.")
        return redirect("dashboard:gmail_home")

    request.session["gmail_oauth_state"] = state
    return redirect(authorization_url)


@staff_member_required(login_url="/admin/login/")
@never_cache
def gmail_callback(request):
    expected_state = request.session.pop("gmail_oauth_state", None)
    received_state = request.GET.get("state", "")
    if (
        not expected_state
        or not received_state
        or not compare_digest(expected_state, received_state)
    ):
        messages.error(request, "Gmail sign-in could not be verified. Please try again.")
        return redirect("dashboard:gmail_home")

    if request.GET.get("error"):
        messages.error(request, "Google sign-in was not completed.")
        return redirect("dashboard:gmail_home")

    try:
        flow = create_oauth_flow(state=expected_state)
        flow.fetch_token(authorization_response=request.build_absolute_uri())
        credentials = flow.credentials
        credential_data = credentials_to_session(credentials)
        profile = gmail_api_request(credentials, "profile")
    except (OAuth2Error, RequestException, ValueError):
        logger.exception("Gmail OAuth authorization failed.")
        messages.error(request, "Could not connect to Gmail. Please try signing in again.")
        return redirect("dashboard:gmail_home")

    account_email = profile.get("emailAddress")
    if not isinstance(account_email, str) or not account_email:
        logger.error("Gmail profile response did not include an email address.")
        messages.error(request, "Google did not return a Gmail address for this account.")
        return redirect("dashboard:gmail_home")

    request.session["gmail_credentials"] = credential_data
    request.session["gmail_account"] = account_email
    messages.success(request, f"Connected Gmail account {account_email}.")
    return redirect("dashboard:gmail_inbox")


@staff_member_required(login_url="/admin/login/")
@never_cache
def gmail_inbox(request):
    return _gmail_message_list(request, "INBOX", "Inbox")


@staff_member_required(login_url="/admin/login/")
@never_cache
def gmail_sent(request):
    return _gmail_message_list(request, "SENT", "Sent")


@staff_member_required(login_url="/admin/login/")
@never_cache
def gmail_message_detail(request, message_id):
    credentials = _require_gmail_credentials(request)
    if not credentials:
        return redirect("dashboard:gmail_home")

    try:
        email_data = gmail_api_request(
            credentials,
            f"messages/{quote(message_id, safe='')}",
            params={"format": "full"},
        )
    except RequestException as error:
        return _gmail_api_failure(request, error, "load this email")

    payload = email_data.get("payload", {})
    headers = message_headers(payload)
    sender_name, sender_email = parseaddr(headers.get("from", ""))
    message_id_header = " ".join(headers.get("message-id", "").split())
    references = " ".join(headers.get("references", "").split())
    if message_id_header:
        references = f"{references} {message_id_header}".strip()
    subject = headers.get("subject", "(No subject)")
    reply_subject = subject if subject.lower().startswith("re:") else f"Re: {subject}"
    reply_url = ""
    thread_id = email_data.get("threadId", "")
    back_folder = "Sent" if "SENT" in email_data.get("labelIds", []) else "Inbox"
    back_route = "dashboard:gmail_sent" if back_folder == "Sent" else "dashboard:gmail_inbox"
    if sender_email and thread_id:
        reply_url = (
            f"{reverse('dashboard:gmail_compose')}?"
            + urlencode(
                {
                    "recipient": sender_email,
                    "subject": reply_subject,
                    "thread_id": thread_id,
                    "in_reply_to": message_id_header,
                    "references": references,
                }
            )
        )

    return render(
        request,
        "dashboard/gmail_message_detail.html",
        {
            "email": {
                "sender": headers.get("from", ""),
                "recipient": headers.get("to", ""),
                "subject": subject,
                "date": headers.get("date", ""),
                "body": message_body(payload, email_data.get("snippet", "")),
                "reply_url": reply_url,
                "back_folder": back_folder,
                "back_url": reverse(back_route),
            },
            "gmail_account": request.session.get("gmail_account"),
        },
    )


@staff_member_required(login_url="/admin/login/")
@never_cache
@require_http_methods(["GET", "POST"])
def gmail_compose(request):
    credentials = _require_gmail_credentials(request)
    if not credentials:
        return redirect("dashboard:gmail_home")

    if request.method == "POST":
        form = GmailComposeForm(request.POST)
        if form.is_valid():
            email_message = EmailMessage()
            email_message["To"] = form.cleaned_data["recipient"]
            email_message["Subject"] = form.cleaned_data["subject"]
            if form.cleaned_data["in_reply_to"]:
                email_message["In-Reply-To"] = form.cleaned_data["in_reply_to"]
            if form.cleaned_data["references"]:
                email_message["References"] = form.cleaned_data["references"]
            email_message.set_content(form.cleaned_data["body"])
            raw_message = base64.urlsafe_b64encode(
                email_message.as_bytes()
            ).decode("ascii").rstrip("=")
            payload = {"raw": raw_message}
            if form.cleaned_data["thread_id"]:
                payload["threadId"] = form.cleaned_data["thread_id"]
            try:
                gmail_api_request(
                    credentials,
                    "messages/send",
                    method="POST",
                    payload=payload,
                )
            except RequestException as error:
                return _gmail_api_failure(request, error, "send this email")

            messages.success(request, "Email sent.")
            return redirect("dashboard:gmail_sent")
    else:
        form = GmailComposeForm(
            initial={
                field: request.GET.get(field, "")
                for field in (
                    "recipient",
                    "subject",
                    "thread_id",
                    "in_reply_to",
                    "references",
                )
            }
        )

    return render(
        request,
        "dashboard/gmail_compose.html",
        {"form": form, "gmail_account": request.session.get("gmail_account")},
    )


@staff_member_required(login_url="/admin/login/")
@never_cache
@require_POST
def gmail_disconnect(request):
    _clear_gmail_session(request)
    messages.success(request, "Gmail was disconnected from this dashboard session.")
    return redirect("dashboard:home")


@require_POST
def sign_out(request):
    logout(request)
    return redirect("/admin/login/")


def _gmail_message_list(request, label, title):
    credentials = _require_gmail_credentials(request)
    if not credentials:
        return redirect("dashboard:gmail_home")

    params = {"labelIds": label, "maxResults": 25}
    page_token = request.GET.get("page")
    if page_token:
        params["pageToken"] = page_token

    try:
        result = gmail_api_request(credentials, "messages", params=params)
        emails = []
        for item in result.get("messages", []):
            message_id = item.get("id")
            if not message_id:
                continue
            message = gmail_api_request(
                credentials,
                f"messages/{quote(message_id, safe='')}",
                params={
                    "format": "metadata",
                    "metadataHeaders": ["From", "Subject", "Date"],
                },
            )
            headers = message_headers(message.get("payload", {}))
            contact_header = headers.get("to", "") if label == "SENT" else headers.get("from", "")
            sender_name, sender_email = parseaddr(contact_header)
            emails.append(
                {
                    "id": message_id,
                    "sender": sender_name or sender_email or contact_header,
                    "subject": headers.get("subject", "(No subject)"),
                    "date": headers.get("date", ""),
                    "snippet": message.get("snippet", ""),
                }
            )
    except RequestException as error:
        return _gmail_api_failure(request, error, f"load the {title.lower()} emails")

    next_page_url = ""
    next_page_token = result.get("nextPageToken")
    if next_page_token:
        route_name = "dashboard:gmail_inbox" if label == "INBOX" else "dashboard:gmail_sent"
        next_page_url = f"{reverse(route_name)}?{urlencode({'page': next_page_token})}"

    return render(
        request,
        "dashboard/gmail_message_list.html",
        {
            "emails": emails,
            "folder": title,
            "next_page_url": next_page_url,
            "gmail_account": request.session.get("gmail_account"),
        },
    )


def _gmail_credentials(request):
    credentials = credentials_from_session(request.session.get("gmail_credentials"))
    if not credentials or not credentials.valid:
        _clear_gmail_session(request)
        return None
    return credentials


def _require_gmail_credentials(request):
    if not gmail_is_configured():
        messages.error(request, "Configure the Google OAuth environment variables first.")
        return None
    credentials = _gmail_credentials(request)
    if not credentials:
        messages.info(request, "Sign in to Google to access Gmail.")
    return credentials


def _clear_gmail_session(request):
    for key in ("gmail_credentials", "gmail_account", "gmail_oauth_state"):
        request.session.pop(key, None)


def _gmail_api_failure(request, error, action):
    response = getattr(error, "response", None)
    status_code = getattr(response, "status_code", None)
    logger.exception("Gmail API request failed while attempting to %s.", action)
    if status_code == 401:
        _clear_gmail_session(request)
        messages.error(request, "Gmail authorization expired. Sign in to Google again.")
        return redirect("dashboard:gmail_home")
    if status_code == 403:
        messages.error(
            request,
            "Gmail denied this request. Reconnect and approve the requested mail permissions.",
        )
        return redirect("dashboard:gmail_home")
    if status_code:
        messages.error(
            request,
            f"Could not {action}; Gmail returned HTTP {status_code}.",
        )
    else:
        messages.error(request, f"Could not {action}; check your internet connection.")
    return redirect("dashboard:gmail_home")
