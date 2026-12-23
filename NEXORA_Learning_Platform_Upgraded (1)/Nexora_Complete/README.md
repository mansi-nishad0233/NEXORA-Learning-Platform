# NEXORA — IT Skills Learning & Career Growth Platform

Nexora is a multi-level IT learning platform for beginners, students, working professionals and experienced developers. The MVP includes learning, practice, career tools and a community.

## Features included
- Registration/login with Werkzeug password hashing
- 24 curated IT courses across Programming, Web Development, Data & Analytics, AI/ML, Cloud & DevOps, Cybersecurity, IT Foundations, Design and QA
- Course search, category/level filters, enrolment and progress tracking
- **NEW:** clickable topic-by-topic lessons with objectives, study notes, practical tasks and quick checks
- **NEW:** lesson completion saved per student; course progress and completion records update automatically
- Daily study planner
- Gemini-powered AI Career Mentor
- AI Resume Review for pasted resume text
- Resume Builder with browser Print → Save as PDF
- Personal skill inventory
- AI Skill Gap Analyzer with role-specific 30/60/90-day plan
- AI Mock Interview question generation and answer feedback
- Starter coding practice challenges (simple expected-answer checks; no arbitrary server-side code execution)
- Job discovery and saved jobs (sample/demo listings, not live vacancies)
- Developer Community with discussions and replies
- Course completion records (not accredited certificates)
- GitHub profile link
- Basic admin overview (email configured through ADMIN_EMAIL)
- Responsive design and technology imagery

## Run on Windows PowerShell
Open PowerShell in the extracted `Nexora_Complete` folder:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `.env` and set a new Gemini API key (never paste it into chat or commit `.env`):

```env
GEMINI_API_KEY=YOUR_NEW_API_KEY
GEMINI_MODEL=gemini-2.5-flash
SECRET_KEY=use-a-long-random-secret
ADMIN_EMAIL=your-admin-email@example.com
```

Then run:

```powershell
python app.py
```

Open `http://127.0.0.1:5000`.

Python 3.11+ is recommended. SQLite database `nexora.db` is created automatically.

## Course lessons
Open Courses → choose a course → click any module in “What you will learn”. Each module opens a study page with lesson objectives, notes, a practical task, a quick-check answer and previous/next navigation. Sign in to mark lessons complete. Completing every lesson records the course completion entry.

## AI API
AI features use Google's Gemini `generateContent` REST endpoint from the server. If no key is configured, AI pages show a clear setup message and other modules still work. Model availability and quota depend on the Google AI Studio project. API usage may have limits or costs. The API key must remain server-side in `.env`.

## Admin
Register a normal account, set the exact same email in `ADMIN_EMAIL` inside `.env`, then restart the app. Visit `/admin`.

## Before a public production launch
This is a functional MVP, not a fully audited production system. Before accepting real users, add CSRF protection, rate limiting, email verification, password reset, secure cookie/session settings, database migrations and managed PostgreSQL, backups, logging/monitoring, privacy policy/terms and consent, content moderation/reporting, and a security review. Connect a verified job feed before calling listings live. A safe isolated code-execution judge requires separate sandbox infrastructure. Course completion records are Nexora acknowledgements, not accredited qualifications. External images and Google Fonts require internet access.
