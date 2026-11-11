# SkillMatch AI 3.0 — Viva & Project Presentation Slide Deck

---

## Slide 1: Title & Introduction
- **Project Title:** SkillMatch AI 3.0 — AI-Powered Career Readiness, Company Matching, Skill Validation and Learning Platform
- **Sub-title:** End-to-End Placement Enablement Platform for CSE Undergraduates
- **Domain:** Artificial Intelligence, Natural Language Processing, Full-Stack Web Engineering
- **Target Academic Batch:** 2026 Batch Campus Placements

---

## Slide 2: The Core Problem
- **Resume-to-Job Disconnect:** Students struggle to translate academic coursework into industry job role qualifications.
- **Opaque Scoring:** Existing tools output arbitrary percentages with no explainability or mathematical basis.
- **Superficial Skill Validation:** Marking courses "completed" does not prove practical coding competence.
- **Fabricated Links:** Job aggregators post broken links, third-party spam, and non-existent vacancies.

---

## Slide 3: The SkillMatch AI 3.0 Solution
- **PyMuPDF Resume Parsing:** Automatic entity and skill extraction from PDF/TXT resumes.
- **Explainable AI Matching:** TF-IDF Cosine Similarity + Weighted Skill Overlap + Proficiency Alignment.
- **Anti-Fabrication Company Intelligence:** 10 verified tech employers with audited official domains.
- **Evidence-Based Validation:** In-browser Python algorithm sandbox & in-memory SQLite query challenges.
- **Predictive Simulator:** "What If I Learn This Skill?" career readiness modeling.

---

## Slide 4: Technology Stack
- **Backend:** Python 3.13, Flask 3.1.3, SQLAlchemy 2.0 ORM, Werkzeug
- **AI / NLP:** Scikit-Learn 1.9.1 (TF-IDF Vectorizer), PyMuPDF 2.1 (`fitz`), NumPy
- **Database:** SQLite 3 (25 normalized relational tables with foreign keys and cascade rules)
- **Frontend:** HTML5, Modern CSS3 Design Tokens, Bootstrap 5.3.3, Chart.js 4, Bootstrap Icons

---

## Slide 5: System Architecture & Data Flow
- **Client Layer:** Responsive SaaS interface with radar charts, code runner consoles, and audit badges.
- **Application Controller Layer:** 12 Flask blueprints enforcing role-based security.
- **AI Core Layer:** Document parsing, vector space modeling, gap ranking, and sandbox code execution.
- **Persistence Layer:** ACID-compliant SQLite schema tracking students, credentials, attempts, and company links.

---

## Slide 6: PyMuPDF AI Resume Parsing
- **Zero Cloud Dependencies:** Fast, local-first PDF document extraction using PyMuPDF.
- **Entity Extraction:** Identifies Degree, Branch, CGPA, College, Graduation Year, Projects, and Work Experience.
- **Skill Mapping:** Categorizes extracted keywords into 50+ master technical and soft skill categories.

---

## Slide 7: Explainable TF-IDF Matching Formula
- **Mathematical Formulation:**
  $$\text{Composite Score} = (0.30 \times \text{TFIDF Sim}) + (0.45 \times \text{Weighted Overlap}) + (0.25 \times \text{Proficiency Alignment})$$
- **Weighting Strategy:**
  - Critical Skills: 2.0x multiplier
  - Core Skills: 1.5x multiplier
  - Preferred Skills: 1.0x multiplier
- **Explainability:** Renders explicit rationale outlining qualified skills, partial deficits, and missing prerequisites.

---

## Slide 8: Multi-Tier Gap Analysis & Roadmaps
- **Priority Categorization:** Classifies deficits into **High, Medium, or Low** priority based on role criticality.
- **Learning Hours Estimation:** Calculates required study hours based on proficiency gaps.
- **Curated Free Resources:** Direct links to official documentation (Python, PostgreSQL, MDN) and free YouTube series (Abdul Bari, Gate Smashers, freeCodeCamp).

---

## Slide 9: Evidence-Based Skill Validation
- **Quality Gate Policy:** Students **cannot** upgrade proficiency ratings solely by watching videos.
- **Interactive Python Sandbox:** Runs student functions against automated test cases in an execution sandbox.
- **In-Memory SQLite Engine:** Executes SQL queries and asserts table row parity against model solutions.
- **Proficiency Upgrades:** Passing scores ($\ge 70\%$) upgrade proficiency from Level 1 to 5 and issue audit badges.

---

## Slide 10: Verified Company Gateways (10 Tech Giants)
- **Audited Companies:** Infosys, TCS, Wipro, Accenture, IBM, Capgemini, Microsoft, Amazon, Google, Cognizant.
- **8 Mandatory Portals:** Website, Careers, Openings, Descriptions, Direct Apply, Recruitment Process, Public Interview Information (or official candidate notice), and Candidate Portal.
- **Verification Badges:** VERIFIED, NEEDS REVIEW, EXPIRED, UNAVAILABLE with live re-verify triggers.

---

## Slide 11: "What If I Learn This Skill?" Simulator
- **Predictive What-If Modeling:** Allows students to hypothesize acquiring 1 or more missing skills.
- **Delta Analysis:** Calculates before-and-after match scores, coverage gains, and newly unlocked company eligibility.
- **Integrity Guarantee:** Clear disclaimers prevent simulated skills from altering validated database credentials.

---

## Slide 12: Placement Prep & Admin Console
- **Placement Prep:** Aptitude quizzes (Quantitative, Logical, Verbal), technical MCQs, and mock technical interview question banks with model answers.
- **Administrative Control:** Bulk company link verification, educational resource additions, and assessment question management.

---

## Slide 13: Testing & Quality Assurance
- **Automated Test Suite:** 17 comprehensive unit, route, database, AI, and security tests.
- **Result:** **17 Passed, 0 Failed, 0 Errors in 7.87s**.
- **Coverage:** Complete validation of password hashing, PyMuPDF extraction, TF-IDF scoring, code execution sandboxing, link audits, and route access control.

---

## Slide 14: Conclusion & Demonstration
- **Key Takeaway:** SkillMatch AI 3.0 replaces superficial job boards with an authentic, explainable, and rigorous placement readiness companion for CSE undergraduates.
- **Live System Demo:** Ready for review and execution.
- **Thank you! Questions & Discussion.**
