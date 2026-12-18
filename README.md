# SupportDesk AI

**An AI-powered customer support ticket management system built with Django and Groq.**

SupportDesk AI helps businesses streamline customer support operations by combining intelligent ticket analysis with an organized ticket management workflow. It uses AI to analyze customer complaints, identify ticket categories, assess sentiment and priority, and generate suggested responses for support staff.

The platform also enables teams to manage tickets, assign responsibilities, track activities and monitor support performance from a centralized dashboard.

## Live Demo

**Live Application:** https://t2nq33b9-django-supportdesk-ai.apps-1.websson.cloud

## Key Features

### AI-Powered Ticket Analysis
- Automatically analyzes incoming support tickets.
- Identifies ticket categories.
- Detects customer sentiment.
- Determines ticket priority.
- Generates AI-assisted response suggestions.

### Ticket Management
- Create and manage support tickets.
- Track ticket statuses.
- Search and filter tickets.
- Assign tickets to support staff.
- Monitor overdue tickets.

### Team Collaboration
- Staff assignment and notifications.
- Internal staff comments.
- Customer response history.
- Ticket activity timeline.

### Dashboard and Analytics
- Overview of support ticket statistics.
- Ticket status distribution.
- Performance and analytics charts.
- Staff performance monitoring.
- Overdue ticket tracking.

### Authentication
- Secure staff login.
- Protected application pages.
- Staff account management.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Django | Web framework |
| PostgreSQL | Production database |
| Groq API | AI-powered ticket analysis |
| OpenAI-compatible SDK | AI API integration |
| Tailwind CSS | User interface styling |
| Gunicorn | Production application server |
| WhiteNoise | Static file serving |

## How the AI Agent Works

1. A customer support ticket is submitted.
2. The AI agent processes the ticket content.
3. The system identifies its category, sentiment and priority.
4. AI generates a suggested response.
5. Support staff review the analysis and suggested response.
6. Staff manage the ticket through the support dashboard.

## Local Installation

**1. Clone the repository**

```bash
git clone https://github.com/joesyjoe/SupportDeskAI.git
cd SupportDeskAI
```

**2. Create and activate a virtual environment**

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Configure environment variables**

Create a `.env` file in the project root:

```env
DJANGO_SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
GROQ_API_KEY=your-groq-api-key
```

For PostgreSQL, configure `DATABASE_URL` with your database connection string.

**5. Apply database migrations**

```bash
python manage.py migrate
```

**6. Create an administrator account**

```bash
python manage.py createsuperuser
```

**7. Start the development server**

```bash
python manage.py runserver
```

Open `http://127.0.0.1:8000/` in your browser.

## Project Objective

SupportDesk AI was developed to demonstrate how artificial intelligence can be integrated into everyday business operations to improve customer support workflows, reduce manual ticket analysis and help support teams respond more efficiently.

## Deployment

The application is deployed using Uppcoder, with PostgreSQL as its production database.

## Author

**Joseph Ewere**

Self-taught Software Developer | Python & Django | AI Automation

GitHub: https://github.com/joesyjoe

---

*SupportDesk AI — Making customer support smarter with AI.*
:::