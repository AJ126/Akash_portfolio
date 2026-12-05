import base64
from datetime import datetime, timezone
from email.header import decode_header, make_header
from html.parser import HTMLParser

from django.conf import settings
from google.auth.transport.requests import AuthorizedSession
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow

GMAIL_SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.send",
]
GMAIL_API_ROOT = "https://gmail.googleapis.com/gmail/v1/users/me"


def gmail_is_configured():
    return bool(
        settings.GOOGLE_OAUTH_CLIENT_ID
        and settings.GOOGLE_OAUTH_CLIENT_SECRET
        and settings.GOOGLE_OAUTH_REDIRECT_URI
    )


def create_oauth_flow(state=None):
    flow = Flow.from_client_config(
        {
            "web": {
                "client_id": settings.GOOGLE_OAUTH_CLIENT_ID,
                "client_secret": settings.GOOGLE_OAUTH_CLIENT_SECRET,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "redirect_uris": [settings.GOOGLE_OAUTH_REDIRECT_URI],
            }
        },
        scopes=GMAIL_SCOPES,
        state=state,
    )
    flow.redirect_uri = settings.GOOGLE_OAUTH_REDIRECT_URI
    return flow


def credentials_to_session(credentials):
    if not credentials.token or not credentials.expiry:
        raise ValueError("Google did not return a usable Gmail access token.")
    return {
        "access_token": credentials.token,
        "expiry": credentials.expiry.isoformat(),
    }


def credentials_from_session(session_data):
    if not isinstance(session_data, dict):
        return None
    access_token = session_data.get("access_token")
    expiry_value = session_data.get("expiry")
    if not isinstance(access_token, str) or not access_token:
        return None
    if not isinstance(expiry_value, str) or not expiry_value:
        return None
    try:
        expiry = datetime.fromisoformat(expiry_value)
    except ValueError:
        return None
    if expiry.tzinfo is not None:
        expiry = expiry.astimezone(timezone.utc).replace(tzinfo=None)
    return Credentials(token=access_token, expiry=expiry, scopes=GMAIL_SCOPES)


def gmail_api_request(credentials, path, *, method="GET", params=None, payload=None):
    session = AuthorizedSession(credentials)
    response = session.request(
        method,
        f"{GMAIL_API_ROOT}/{path.lstrip('/')}",
        params=params,
        json=payload,
        timeout=20,
    )
    response.raise_for_status()
    if not response.content:
        return {}
    return response.json()


def message_headers(payload):
    headers = {}
    for header in payload.get("headers", []):
        value = header.get("value", "")
        try:
            value = str(make_header(decode_header(value)))
        except (LookupError, UnicodeDecodeError):
            pass
        headers[header.get("name", "").lower()] = value
    return headers


def message_body(payload, snippet=""):
    parts = list(_walk_parts(payload))
    for mime_type in ("text/plain", "text/html"):
        for part in parts:
            if part.get("mimeType") == mime_type:
                body = part.get("body", {}).get("data")
                if body:
                    decoded = _decode_body(body)
                    if mime_type == "text/html":
                        return _html_to_text(decoded)
                    return decoded
    return snippet


def _walk_parts(part):
    yield part
    for child in part.get("parts") or []:
        yield from _walk_parts(child)


def _decode_body(encoded):
    padded = encoded + "=" * (-len(encoded) % 4)
    return base64.urlsafe_b64decode(padded).decode("utf-8", errors="replace")


class _HTMLToText(HTMLParser):
    _BLOCK_TAGS = {"br", "div", "li", "p", "tr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self._text = []
        self._ignored_tags = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style"}:
            self._ignored_tags += 1
        elif tag in self._BLOCK_TAGS:
            self._text.append("\n")

    def handle_endtag(self, tag):
        if tag in {"script", "style"} and self._ignored_tags:
            self._ignored_tags -= 1
        elif tag in self._BLOCK_TAGS:
            self._text.append("\n")

    def handle_data(self, data):
        if not self._ignored_tags:
            self._text.append(data)

    @property
    def text(self):
        return "".join(self._text)


def _html_to_text(content):
    parser = _HTMLToText()
    parser.feed(content)
    return "\n".join(
        line.strip()
        for line in parser.text.splitlines()
        if line.strip()
    )
