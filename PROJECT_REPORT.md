# SkillMatch AI 3.0 — Comprehensive Project Report

**Project Title:** AI-Powered Career Readiness, Company Matching, Skill Validation and Learning Platform  
**Target Audience:** Computer Science and Engineering (CSE) Students preparing for Placements and Internships  
**Academic Batch:** 2026 Graduating Class  
**Technology Stack:** Python 3.13, Flask 3.1.3, SQLAlchemy 2.0, Scikit-Learn 1.9.1, PyMuPDF 2.1, SQLite 3, Bootstrap 5.3.3, Chart.js 4  

---

## 1. Executive Summary & Abstract

Undergraduate students in Computer Science and Engineering frequently encounter significant challenges transitioning from theoretical curricula to industry placement readiness. Existing career portals suffer from critical limitations: they present opaque matching percentages, fabricate unverified recruitment links, lack evidence-based verification, and upgrade proficiency levels merely because a student clicks "mark as completed."

**SkillMatch AI 3.0** addresses this challenge through a completely functional, explainable, and rigorous web platform. By coupling **PyMuPDF-driven resume extraction** with an **explainable multi-tier TF-IDF and weighted skill matching engine**, the platform diagnoses precise competency deficits across 10 top career roles. Crucially, the system enforces an **anti-fabrication link verification policy** across 10 global tech employers (Infosys, TCS, Wipro, Accenture, IBM, Capgemini, Microsoft, Amazon, Google, Cognizant) and requires **evidence-based interactive assessments** (Python algorithm sandboxes, in-memory SQLite challenges, and timed MCQs) before granting official proficiency upgrades.

---

## 2. Problem Statement & Motivation

During campus placement seasons, students routinely face three core friction points:
1. **Information Asymmetry:** Job descriptions frequently list ambiguous buzzwords without articulating exact proficiency expectations or real workplace responsibilities.
2. **Fabricated & Broken Job Information:** Third-party aggregators routinely display obsolete application deadlines, dead links, or misleading interview calls.
3. **Superficial Skill Claims:** Traditional resume screening assumes claimed skills reflect genuine capability without evidence-based validation.

**SkillMatch AI 3.0** provides a transparent, local-first, free-tier executable platform that mathematically evaluates student resumes, sequences customized learning roadmaps with free verified educational resources, validates skill proficiency through code execution, and simulates hypothetical career progress.

---

## 3. System Architecture & Modules

The platform is designed around 10 modular backend and AI services:

### A. Authentication & Student Profile Management
- Secure password hashing using PBKDF2 with SHA-256 via Werkzeug.
- Role-based access control (`student` vs `admin`) with decorators `@login_required` and `@admin_required`.
- Student profile tracking: University, Degree, Branch, CGPA, target career role, and dream company.

### B. AI Resume Analyzer Engine (`app/ai/resume_parser.py`)
- Direct PDF binary parsing via PyMuPDF (`fitz`), eliminating fragile cloud OCR dependencies.
- Dual-pass NLP keyword matching across 50+ master CSE technical competencies and soft skills.
- Automated extraction of candidate degree, college name, CGPA, graduation batch, academic projects, and internship history.

### C. Explainable AI Skill Matcher (`app/ai/skill_matcher.py`)
- Employs Scikit-Learn `TfidfVectorizer` (sublinear term frequency scaling, n-gram range 1-2).
- Combines cosine vector similarity with multi-tier importance weights:
  - **Critical Skills:** Weight = 2.0
  - **Core Skills:** Weight = 1.5
  - **Preferred Skills:** Weight = 1.0
- Computes proficiency ratios (\(\text{Current} / \text{Required}\)) and outputs transparent rationale strings.

### D. Skill Gap Diagnostic & Roadmap Generator (`app/ai/gap_analyzer.py` & `app/routes/roadmap.py`)
- Ranks deficits into **High, Medium, and Low** priorities based on role criticality and deficiency level.
- Computes estimated learning effort (hours) based on proficiency deficits.
- Associates verified educational materials (official documentation from Python.org, PostgreSQL.org, React.dev, MDN, alongside free YouTube series from Abdul Bari, Gate Smashers, and freeCodeCamp).

### E. Evidence-Based Skill Validation Engine (`app/ai/evaluator.py`)
- **Python Execution Sandbox:** Executes candidate algorithm submissions against test case assertions with restricted builtins (`exec` sandbox).
- **SQLite In-Memory Query Engine:** Creates dynamic in-memory databases, runs sample data scripts, executes student SQL queries, and benchmarks results against solution sets.
- **Skill Upgrade Rule:** Student proficiency levels (1 to 5) are updated **only upon scoring \(\ge 70\%\)** on formal tests.

### F. Official Link Verification Service (`app/services/link_verifier.py`)
- Whitelist domain validation against verified corporate registries (`*.infosys.com`, `*.tcs.com`, `*.microsoft.com`, etc.).
- Active HTTP status code checks (distinguishing accessible responses from 404, 410, and redirect chains).
- Anti-fabrication compliance: confidential interview processes display:
  *"Interview information is provided to shortlisted candidates through official recruitment communication."*

### G. Career Path Comparison & What-If Simulator (`app/ai/simulator.py`)
- Side-by-side comparative analysis across at least three career paths.
- Predictive "What If I Learn This Skill?" modeling simulating score lifts without altering validated credentials.

### H. Placement Preparation & Admin Dashboard
- Quantitative, logical, and verbal aptitude question bank.
- Curated technical mock interview questions with model answers and evaluation guidance.
- Complete admin panel for bulk link audits, question additions, and educational resource curation.

---

## 4. Database Schema Design (25 Entities)

The database uses a normalized SQLite architecture configured with foreign keys and cascade deletions:
1. `users` (id, email, password_hash, full_name, role, is_active, created_at, last_login)
2. `students` (id, user_id, college, branch, graduation_year, cgpa, target_role_id, target_company_id, career_readiness_score)
3. `skills` (id, name, slug, category, description, icon, difficulty_level)
4. `student_skills` (id, student_id, skill_id, self_rating, validated_rating, is_validated, source)
5. `validated_skills` (id, student_id, skill_id, proficiency_level, badge_name, score_percentage, validated_at)
6. `skill_assessments` (id, title, skill_id, category, assessment_type, target_proficiency, passing_percentage, duration_minutes)
7. `assessment_attempts` (id, student_id, assessment_id, score_percentage, passed, proficiency_awarded, answers_json)
8. `student_skill_evidence` (id, student_id, skill_id, evidence_type, title, description, link_or_ref, verified_at, score)
9. `companies` (id, name, slug, industry, headquarters, size, description, rating, hiring_status, verified_status)
10. `job_roles` (id, title, slug, department, experience_level, description, avg_salary_lpa, icon)
11. `role_skills` (id, role_id, skill_id, importance, required_proficiency, weight)
12. `role_responsibilities` (id, role_id, responsibility_text, order_num)
13. `job_descriptions` (id, company_id, role_id, title, source_url, location, job_type, raw_text, verified_date)
14. `job_requirement_skills` (id, job_description_id, skill_id, required_level, is_mandatory)
15. `company_links` (id, company_id, link_type, url, title, status, http_status, notes, last_checked_at)
16. `job_sources` (id, name, base_url, is_official, verification_policy)
17. `learning_resources` (id, skill_id, title, provider, resource_type, url, difficulty, estimated_hours, is_free, is_verified)
18. `student_roadmaps` (id, student_id, target_role_id, generated_at, status, overall_progress_percentage)
19. `roadmap_progress` (id, roadmap_id, skill_id, status, target_proficiency, current_proficiency, started_at, completed_at)
20. `skill_upgrade_history` (id, student_id, skill_id, old_proficiency, new_proficiency, upgraded_at, reason)
21. `career_path_comparisons` (id, student_id, role1_id, role2_id, role3_id, created_at)
22. `career_path_results` (id, comparison_id, role_id, match_percentage, skill_coverage, missing_skills_count)
23. `assessment_questions` (id, assessment_id, question_text, question_type, option_a, option_b, option_c, option_d, correct_option, starter_code, test_cases_json, solution_code, marks)
24. `assessment_results` (id, attempt_id, question_id, student_answer, is_correct, marks_awarded, execution_output)
25. `match_history` (id, student_id, role_id, company_id, match_score, tfidf_similarity, skill_coverage_ratio, breakdown_json)

---

## 5. Automated Verification & Testing Report

An automated test suite was constructed in `tests/test_all.py` testing every layer of the system:

```
Ran 17 tests in 7.870s
Status: OK (17 passed, 0 failures, 0 errors)
```

### Verified Test Scenarios:
1. `test_user_password_hashing`: Passed (PBKDF2 secure verification).
2. `test_database_relationships`: Passed (foreign keys, cascading deletions, constraints).
3. `test_login_success`: Passed (session cookie issuance, redirect).
4. `test_login_invalid_password`: Passed (invalid credentials flagged safely).
5. `test_register_new_student`: Passed (creates user + profile + starter skills).
6. `test_resume_parser_skills_and_education`: Passed (PyMuPDF & regex tokenization).
7. `test_skill_matcher_scoring`: Passed (TF-IDF vector cosine similarity + weighted skill math).
8. `test_gap_analyzer_prioritization`: Passed (critical deficits assigned High priority).
9. `test_simulator_projection_without_mutation`: Passed (calculates before/after lift without database mutation).
10. `test_evaluate_mcq`: Passed (instant grading & marks accumulation).
11. `test_evaluate_python_code_sandbox`: Passed (function execution against assertions).
12. `test_evaluate_python_code_security_block`: Passed (restricts `import os`, `subprocess`, etc.).
13. `test_evaluate_sql_query_in_memory`: Passed (SQLite temporary table execution).
14. `test_link_verifier_official_whitelist`: Passed (domain verification against whitelist).
15. `test_public_routes`: Passed (all public endpoints return HTTP 200).
16. `test_authenticated_student_routes`: Passed (all student views return HTTP 200).
17. `test_admin_route_protection`: Passed (non-admins blocked, admins permitted).

---

## 6. Conclusion

SkillMatch AI 3.0 delivers a modern, production-grade web platform for technical placement preparation. By prioritizing real functionality, verified information, mathematical explainability, and evidence-based assessment over static mockups, the application serves as a benchmark for student placement enablement.
