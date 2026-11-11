# SkillMatch AI 3.0 — Architectural Diagrams & Technical Schemas

This document contains the structural blueprints for **SkillMatch AI 3.0**, modeled using industry-standard Mermaid notations.

---

## 1. Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    USERS ||--o| STUDENTS : "has profile"
    STUDENTS ||--o{ STUDENT_SKILLS : "possesses"
    SKILLS ||--o{ STUDENT_SKILLS : "classified as"
    STUDENTS ||--o{ VALIDATED_SKILLS : "earns"
    SKILLS ||--o{ VALIDATED_SKILLS : "certified in"
    STUDENTS ||--o{ STUDENT_ROADMAPS : "follows"
    JOB_ROLES ||--o{ STUDENT_ROADMAPS : "targeted by"
    STUDENT_ROADMAPS ||--o{ ROADMAP_PROGRESS : "contains"
    SKILLS ||--o{ ROADMAP_PROGRESS : "tracks"
    JOB_ROLES ||--o{ ROLE_SKILLS : "demands"
    SKILLS ||--o{ ROLE_SKILLS : "required by"
    JOB_ROLES ||--o{ ROLE_RESPONSIBILITIES : "involves"
    COMPANIES ||--o{ COMPANY_LINKS : "publishes"
    COMPANIES ||--o{ JOB_DESCRIPTIONS : "posts"
    JOB_ROLES ||--o{ JOB_DESCRIPTIONS : "categorizes"
    JOB_DESCRIPTIONS ||--o{ JOB_REQUIREMENT_SKILLS : "specifies"
    SKILLS ||--o{ JOB_REQUIREMENT_SKILLS : "referenced in"
    SKILLS ||--o{ LEARNING_RESOURCES : "studied via"
    SKILLS ||--o{ SKILL_ASSESSMENTS : "evaluated by"
    SKILL_ASSESSMENTS ||--o{ ASSESSMENT_QUESTIONS : "consists of"
    STUDENTS ||--o{ ASSESSMENT_ATTEMPTS : "undertakes"
    SKILL_ASSESSMENTS ||--o{ ASSESSMENT_ATTEMPTS : "records"
    ASSESSMENT_ATTEMPTS ||--o{ ASSESSMENT_RESULTS : "scores"
    ASSESSMENT_QUESTIONS ||--o{ ASSESSMENT_RESULTS : "answers"
    STUDENTS ||--o{ SKILL_UPGRADE_HISTORY : "logs"
    SKILLS ||--o{ SKILL_UPGRADE_HISTORY : "upgraded in"
    STUDENTS ||--o{ MATCH_HISTORY : "tracks"
    JOB_ROLES ||--o{ MATCH_HISTORY : "evaluated against"

    USERS {
        int id PK
        string email
        string password_hash
        string full_name
        string role
        datetime created_at
    }

    STUDENTS {
        int id PK
        int user_id FK
        string college
        string branch
        int graduation_year
        float cgpa
        int target_role_id FK
        int target_company_id FK
        float career_readiness_score
    }

    SKILLS {
        int id PK
        string name
        string slug
        string category
        string difficulty_level
    }

    JOB_ROLES {
        int id PK
        string title
        string slug
        string department
        string avg_salary_lpa
    }

    COMPANIES {
        int id PK
        string name
        string slug
        string industry
        string hiring_status
        string verified_status
    }

    COMPANY_LINKS {
        int id PK
        int company_id FK
        string link_type
        string url
        string title
        string status
        int http_status
        datetime last_checked_at
    }
```

---

## 2. UML Class Diagram

```mermaid
classDiagram
    class User {
        +int id
        +string email
        +string password_hash
        +string full_name
        +string role
        +set_password(password)
        +check_password(password) bool
    }

    class StudentProfile {
        +int id
        +string college
        +string branch
        +int graduation_year
        +float cgpa
        +float career_readiness_score
        +string resume_extracted_text
        +string resume_parsed_data
    }

    class ResumeParser {
        +extract_text_from_file(file_path) string
        +parse_resume(text) Dict
        -_extract_skills(text) Tuple
        -_extract_education(text) Dict
        -_extract_projects(text) List
    }

    class SkillMatcher {
        +vectorizer TfidfVectorizer
        +compute_match(candidate_text, skills_map, role_title, role_desc, role_skills) Dict
        -_generate_explanation(...) string
    }

    class SkillGapAnalyzer {
        +analyze_gaps(matched_breakdown) List
    }

    class CareerReadinessSimulator {
        +simulate_upgrade(candidate_text, skills_map, role_title, role_desc, role_skills, upgrades) Dict
    }

    class AssessmentEvaluator {
        +evaluate_mcq(question, student_answer) Dict
        +evaluate_python_code(code_str, test_cases_json) Dict
        +evaluate_sql_query(user_query, schema_json, solution_query) Dict
    }

    class LinkVerificationEngine {
        +verify_link(url, company_slug, link_type) Dict
    }

    User "1" -- "1" StudentProfile : has
    StudentProfile ..> ResumeParser : uses
    StudentProfile ..> SkillMatcher : matches
    SkillMatcher ..> SkillGapAnalyzer : feeds
    StudentProfile ..> CareerReadinessSimulator : simulates
    StudentProfile ..> AssessmentEvaluator : tests
```

---

## 3. UML Sequence Diagram: End-to-End Skill Upgrade Flow

```mermaid
sequenceDiagram
    autonumber
    actor Student
    participant UI as Web Frontend (Bootstrap / JS)
    participant Flask as Flask Controller (Validation Route)
    participant Evaluator as AssessmentEvaluator
    participant DB as SQLite Database
    participant Matcher as SkillMatcher

    Student->>UI: Selects "Take Python Assessment"
    UI->>Flask: GET /validation/take/1
    Flask->>DB: Fetch Questions & Test Cases
    DB-->>Flask: Return Assessment Data
    Flask-->>UI: Render Timed Quiz / Code Runner

    Student->>UI: Submits Code / Answers
    UI->>Flask: POST /validation/submit/1
    Flask->>Evaluator: evaluate_mcq() / evaluate_python_code()
    Evaluator-->>Flask: Score: 85%, Status: PASSED

    alt Passed (Score >= Passing %)
        Flask->>DB: Update student_skills (validated_rating = 4, is_validated = True)
        Flask->>DB: Insert validated_skills badge ("Verified Practitioner")
        Flask->>DB: Insert skill_upgrade_history (old=2, new=4, reason="Score 85%")
        Flask->>Matcher: Recalculate Career Readiness Score
        Matcher-->>Flask: New Score: 78.5% (+8.5% lift)
        Flask->>DB: Update student.career_readiness_score
        DB-->>Flask: Commit Transaction
        Flask-->>UI: Display Results Page with Badge & Score Lift
        UI-->>Student: Congratulatory UI with Upgraded Badge
    else Failed (Score < Passing %)
        Flask->>DB: Log attempt in assessment_attempts (passed=False)
        Flask-->>UI: Display Results Page (No Proficiency Upgrade Awarded)
        UI-->>Student: Display Detailed Explanations & Study Recommendation
    end
```

---

## 4. Data Flow Diagram (DFD Level 0: Context Diagram)

```mermaid
graph TD
    Student["CSE Student"] -->|Uploads Resume / Enters Code & Answers| System["SkillMatch AI 3.0 Platform"]
    System -->|Returns Extracted Profile, Gap Analysis & Verified Links| Student
    Admin["System Administrator"] -->|Adds Roles, JDs, Curation & Links| System
    System -->|Provides Verification Logs & Metrics| Admin
    External["Official Company Portals"] -->|Whitelisted Domain Audit & HTTP Headers| System
```

---

## 5. Data Flow Diagram (DFD Level 1)

```mermaid
graph TD
    User["Student User"] -->|PDF/TXT Resume| P1["1.0 Resume Parsing Engine"]
    P1 -->|Text & Tokens| P2["2.0 NLP Skill Extractor"]
    P2 -->|Parsed Skills & Education| D1[("Student Profile DB")]
    
    D1 -->|Candidate Vector| P3["3.0 TF-IDF Skill Matcher"]
    D2[("Job Roles & Requirements DB")] -->|Role Vector & Weights| P3
    P3 -->|Composite Match Score| P4["4.0 Skill Gap Diagnostic"]
    P4 -->|Prioritized Gaps| D3[("Roadmap Progress DB")]
    
    D3 -->|Target Missing Skills| P5["5.0 Personalized Roadmap Generator"]
    D4[("Verified Educational Resources DB")] --> P5
    P5 -->|Curated Study Sequence| User
    
    User -->|Assessment Answers / Code| P6["6.0 Sandbox Evaluation Engine"]
    P6 -->|Pass/Fail & Upgrades| D5[("Validated Credentials DB")]
    D5 -->|Updated Proficiency| P3
    
    D6[("Company Gateways DB")] --> P7["7.0 Domain & HTTP Link Verifier"]
    P7 -->|Audit Status| User
```

---

## 6. High-Level Algorithmic Flowchart

```mermaid
flowchart TD
    Start(["Student Registers & Logs In"]) --> Choice{"Action Choice"}
    
    Choice -->|Resume Upload| Upload["PyMuPDF Extracts Text & Entities"]
    Upload --> SyncSkills["Match & Store Skills in DB"]
    SyncSkills --> CalcMatch["Execute TF-IDF + Weighted Cosine Matching"]
    
    Choice -->|Explore Companies| BrowseComp["Browse 10 Verified Companies"]
    BrowseComp --> CheckLink{"Open Link"}
    CheckLink --> AuditLink["Run Domain Whitelist & HTTP Status Check"]
    AuditLink --> OfficialPortal["Access Official Portal / View Notice"]
    
    Choice -->|Skill Assessment| TakeTest["Start Timed Quiz / Code Runner"]
    TakeTest --> GradeTest{"Evaluate Answers (Score >= 70%?)"}
    GradeTest -->|YES| Upgrade["Upgrade Proficiency Level 1-5 & Award Badge"]
    GradeTest -->|NO| NoUpgrade["Maintain Current Rating & Recommend Roadmap"]
    
    Upgrade --> Recalc["Recalculate Career Readiness Score"]
    NoUpgrade --> Study["Study Verified Docs & YouTube Tutorials"]
    
    CalcMatch --> Recalc
    Recalc --> ViewDash["Render Executive Dashboard with Chart.js"]
```
