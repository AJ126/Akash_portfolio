# Akash Portfolio

A professional personal portfolio website built using **Python, Django REST Framework, and Angular** to showcase my professional experience, technical skills, projects, achievements, and contact information.

## About the Project

Akash Portfolio is a personal portfolio website designed to present my professional journey as a Full Stack Developer.

It provides information about my technical expertise, work experience, projects I have contributed to, achievements, and professional profiles.

## Tech Stack

### Frontend
- Angular
- TypeScript
- HTML5
- SCSS / CSS3
- Angular Material

### Backend
- Python
- Django
- Django REST Framework
- REST APIs

### Database
- SQLite (Development)
- PostgreSQL (Future / Production)

### Tools
- Git
- GitHub
- VS Code
- Postman

## Project Features

### 1. Home
- Professional introduction.
- Profile information.
- Short summary of my development experience.
- Quick navigation to portfolio sections.

### 2. About Me
- Professional background.
- Career objectives.
- Technical interests.
- Development experience.

### 3. Technical Skills
Showcase my technical knowledge and experience:

- **Programming Languages:** Python, JavaScript, TypeScript
- **Backend:** Django, Django REST Framework, FastAPI
- **Frontend:** Angular, React.js, Angular Material
- **Database:** PostgreSQL, MySQL, SQLite
- **API Technologies:** REST API, GraphQL
- **Cloud:** AWS
- **Tools:** Git, GitHub, Postman

### 4. Work Experience
Display my professional experience, including:

- Company details.
- Job title and responsibilities.
- Technologies used.
- Projects worked on.
- Key contributions and achievements.

### 5. Projects

Showcase my professional projects with descriptions, technologies, responsibilities, and key contributions.

Some projects to highlight:

**Catch – Travel Agency Application**
- Developed RESTful APIs for CRUD operations.
- Implemented email functionality and document downloads.
- Worked with application data and database operations.
- Developed frontend features.
- Technologies: Python, Django REST Framework, React.js, PostgreSQL.

**Gabrial Demo – Custom Map**
- Developed an interactive custom map using Leaflet.
- Displayed training centres on the map.

**Google Hotel Reviews**
- Worked on enhancements to hotel reviews.
- Implemented filters, search functionality, and external reviews.

### 6. Achievements
- Developed interactive frontend components.
- Built and integrated REST APIs.
- Worked with relational databases.
- Implemented custom map functionality.
- Worked with AWS and GraphQL technologies.

### 7. Contact Me
Provide a way for recruiters and companies to connect with me.

- Email: YOUR_EMAIL
- LinkedIn: YOUR_LINKEDIN_URL
- GitHub: YOUR_GITHUB_URL
- Location: India

## Project Structure

```text
Akash_portfolio/
│
├── Backend/
│   ├── manage.py
│   ├── portfolio_backend/
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   │
│   ├── portfolio/
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   └── admin.py
│   │
│   └── requirements.txt
│
├── Frontend/
│   └── akash-portfolio/
│       ├── src/
│       ├── public/
│       ├── angular.json
│       └── package.json
│
├── README.md
└── .gitignore
```

## Installation and Setup

### Prerequisites

Install the following tools:

- Python
- Node.js and npm
- Angular CLI
- Git

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL

cd Akash_portfolio
```

### 2. Backend Setup (Django)

```bash
cd Backend

python -m venv venv
```

Activate the virtual environment.

**Windows:**

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install django djangorestframework django-cors-headers
```

Create database migrations:

```bash
python manage.py makemigrations
python manage.py migrate
```

Start the Django development server:

```bash
python manage.py runserver
```

Backend URL:

```text
http://127.0.0.1:8000/
```

The root route returns a JSON health check: `{"message":"Akash Portfolio Backend is running!","status":"success"}`.

### 3. Frontend Setup (Angular)

Open another terminal:

```bash
cd Frontend/akash-portfolio
```

Install dependencies:

```bash
npm install
```

Start Angular:

```bash
ng serve
```

Frontend URL:

```text
http://localhost:4200/
```

## Application Architecture

```text
       Angular Frontend
              |
              |
         HTTP Requests
              |
              v
       Django REST APIs
              |
              |
         Serializers
              |
              |
         Django Models
              |
              v
           Database
```

## Future Enhancements

- Responsive portfolio design.
- Dynamic project management using Django Admin.
- Resume download functionality.
- Contact form with email integration.
- Project filtering by technology.
- Dark and light theme.
- JWT authentication for administration.
- Portfolio deployment using AWS.

## Author

**Akash Jagtap**

Full Stack Developer | Python | Django | Angular

- LinkedIn: YOUR_LINKEDIN_URL
- GitHub: YOUR_GITHUB_URL
- Email: YOUR_EMAIL

---

⭐ If you find this project interesting, feel free to explore the repository and connect with me!

