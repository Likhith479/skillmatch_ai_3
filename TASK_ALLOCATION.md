# SkillMatch AI 3.0 — Four-Member Team Task Allocation

This matrix details the engineering responsibilities, deliverables, and contributions for a 4-member undergraduate engineering team.

---

## Team Structure & Role Division

| Team Member | Engineering Role | Core Focus Areas |
| :--- | :--- | :--- |
| **Member 1 (Lead)** | **Full-Stack Lead & System Architect** | Application factory, routing architecture, authentication, role-based security, admin console, and project integration. |
| **Member 2** | **AI/ML & NLP Engineer** | PyMuPDF resume parsing, TF-IDF vectorizer, Cosine Similarity matching engine, gap diagnostic math, and What-If simulator algorithms. |
| **Member 3** | **Database Architect & Backend Engineer** | Relational schema design (25 tables), SQLAlchemy ORM models, verified link engine, data seeder, and in-memory SQLite sandbox. |
| **Member 4** | **UI/UX Specialist & QA Lead** | CSS Design System, responsive layouts, Chart.js data visualizations, assessment execution engines, and automated test suite. |

---

## Detailed Sprint & Deliverables Allocation

### Member 1: Full-Stack Lead & System Architect
- **Module Ownership:**
  - `app/__init__.py`: Configured Flask application factory, error handlers (404, 500, 403), and template context processors.
  - `app/routes/auth.py`: Built registration, session handling, secure PBKDF2 password hashing, and profile editing.
  - `app/routes/admin.py`: Implemented protected administrative console with link auditing and question management.
  - `config.py` & `run.py`: Configured environment variables, upload directories, and server launch sequences.
  - Authored `PROJECT_REPORT.md` and `README.md`.

### Member 2: AI/ML & NLP Engineer
- **Module Ownership:**
  - `app/ai/resume_parser.py`: Developed PyMuPDF document text extractor and regex tokenizers for education, CGPA, projects, and skills.
  - `app/ai/skill_matcher.py`: Built Scikit-Learn TF-IDF vector space model, Cosine Similarity matrices, and multi-tier weighted formulas.
  - `app/ai/gap_analyzer.py`: Formulated High, Medium, Low priority ranking logic and study effort estimation algorithms.
  - `app/ai/simulator.py`: Implemented "What If I Learn This Skill?" predictive modeling with delta lift calculations.
  - Authored `PRESENTATION_SLIDES.md` and mathematical whitepaper in `methodology.html`.

### Member 3: Database Architect & Backend Engineer
- **Module Ownership:**
  - `app/models.py`: Architected 25 normalized database models with foreign keys, unique constraints, and cascade delete rules.
  - `app/services/seed_data.py`: Researched and seeded verified data for 10 tech giants, 10 career paths, 40+ skills, and 50+ free learning resources.
  - `app/services/link_verifier.py`: Built domain whitelist engine, HTTP HEAD check, and anti-fabrication compliance notices.
  - `app/routes/tracker.py`: Built Company Requirement Tracker and manual JD skill parsing interface.
  - Authored `ARCHITECTURE_DIAGRAMS.md` (ER Diagram, UML diagrams, DFDs).

### Member 4: UI/UX Specialist & QA Lead
- **Module Ownership:**
  - `app/static/css/style.css`: Crafted modern CSS design system with CSS tokens, cards, badges, focus rings, and mobile breakpoints.
  - `app/static/js/charts.js`: Integrated Chart.js Radar Chart, Bar Chart, and Doughnut Charts with backend API.
  - `app/static/js/assessment.js` & `app/ai/evaluator.py`: Implemented client-side timers, interactive Python sandbox runner, and SQLite query tester.
  - `app/templates/index.html`: Designed the 12-section landing page matching modern career-tech SaaS standards.
  - `tests/test_all.py`: Authored and executed 17 automated unit and integration tests achieving 100% pass rate.

---

## Weekly Sprint Timeline

| Sprint | Milestones Achieved | Primary Owners |
| :--- | :--- | :--- |
| **Week 1-2** | Requirements analysis, database schema normalization (25 tables), Flask app factory setup. | Member 1, Member 3 |
| **Week 3-4** | PyMuPDF resume parsing, TF-IDF vectorizer implementation, company link verification service. | Member 2, Member 3 |
| **Week 5-6** | Interactive Python & SQL evaluation engines, personalized roadmap generator, gap analyzer. | Member 2, Member 4 |
| **Week 7-8** | Modern CSS design tokens, Chart.js integrations, landing page design, career path simulator. | Member 1, Member 4 |
| **Week 9-10**| Placement preparation module, admin dashboard, 17 automated tests, project report & slides. | All Members |
