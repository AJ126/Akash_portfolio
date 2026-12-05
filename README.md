# Akash Portfolio

A responsive Angular portfolio powered by a Django REST API. Profile, about, skills, and experience content is maintained in `backend/portfolio/content.py`; projects are stored in the database and managed through Django admin.

## Project structure

```text
Akash_portfolio/
├── backend/
│   ├── config/                 # Django settings and URL configuration
│   ├── portfolio/              # API, portfolio content, project/contact models and tests
│   ├── dashboard/              # Staff-only portfolio, applications, messages, and Gmail
│   ├── manage.py
│   └── requirements.txt
└── frontend/
    ├── src/app/components/     # Reusable page section components
    ├── src/app/pages/          # Portfolio page template and page-specific CSS
    ├── src/app/route.ts        # Angular route definitions
    ├── src/app/models/         # Shared API response types
    ├── src/app/services/       # HTTP API service
    ├── angular.json
    └── package.json
```

## Requirements

- Python 3.10+
- Node.js 22.22.3+ or 24.15+ and npm

## Run locally

### Django API

In PowerShell:

```powershell
cd D:\Akash_portfolio\backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

The API is available at `http://localhost:8000/api/portfolio/` and `http://localhost:8000/api/contact/`. Contact messages are validated and saved in the local SQLite database. To manage projects, track job applications, and review contact messages in the staff dashboard, sign in at `http://localhost:8000/dashboard/` with a staff or superuser account. Django admin is also available at `http://localhost:8000/admin/`.

Project records can be created, updated, and deleted in the dashboard. Enter technologies as a JSON list, for example `["Python", "Django"]`; start and end dates can be left empty when unknown or ongoing. Project changes in the dashboard are returned by the public portfolio API.

Job applications can be added, updated, and deleted from the dashboard's Applications section. Each record stores the company, role, application date, status, response details, HR contact information, job posting URL, and private notes.

The Gmail section uses Google OAuth and the Gmail API; it never asks for or stores your Gmail password. Enable the Gmail API in Google Cloud, create a **Web application** OAuth client, add your account as a test user, and configure the `gmail.readonly` and `gmail.send` scopes. For the current local dashboard, register this authorized redirect URI:

```text
http://127.0.0.1:8001/dashboard/gmail/callback/
```

Create `backend\.env` with your OAuth client values, then restart Django:

```dotenv
GOOGLE_OAUTH_CLIENT_ID=your-client-id
GOOGLE_OAUTH_CLIENT_SECRET=your-client-secret
GOOGLE_OAUTH_REDIRECT_URI=http://127.0.0.1:8001/dashboard/gmail/callback/
```

Start Django from the backend folder with `python manage.py runserver 127.0.0.1:8001`. If you use another host or port, register and set the matching redirect URI. The `.env` file is ignored by Git; keep the client secret out of source control. Gmail access tokens are kept in the Django session for the current dashboard login; mail content is fetched from Gmail when opened and is not copied into the portfolio database.

### Angular frontend

Open a second PowerShell window:

```powershell
cd D:\Akash_portfolio\frontend
npm install
npm start
```

Open `http://localhost:4200`. The frontend calls the API at `http://localhost:8000/api`; the Django CORS configuration allows this local origin.

The page and section components use external HTML templates. Shared styles are in `frontend/src/styles.css`; page-specific styles are in `frontend/src/app/pages/portfolio-page.component.css`. Angular routes are defined in `frontend/src/app/route.ts`.

## API contract

- `GET /api/portfolio/` — returns profile, about, skills, projects, and experience.
- `POST /api/contact/` — accepts JSON `{ "name", "email", "subject", "message" }`. A successful submission returns `201` with a confirmation message. Invalid submissions return `400` with a top-level `message` and field-specific `errors`.

The backend defaults are development-only. Before deployment, set `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=false`, `DJANGO_ALLOWED_HOSTS`, and `CORS_ALLOWED_ORIGINS` to appropriate values; configure HTTPS, database backups, email delivery, and abuse protection for the contact endpoint. The current endpoint stores messages in the database and does not send email.

## Checks

```powershell
# From backend
python manage.py test

# From frontend
npm run build
```
