import datetime
import json
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

# 1. User Account
class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), default='student', nullable=False) # 'student', 'admin'
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    last_login = db.Column(db.DateTime)

    student_profile = db.relationship('StudentProfile', backref='user', uselist=False, cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'full_name': self.full_name,
            'role': self.role,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

# 2. Student Profile
class StudentProfile(db.Model):
    __tablename__ = 'students'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, unique=True)
    college = db.Column(db.String(150), default='National Institute of Technology / VTU')
    branch = db.Column(db.String(100), default='Computer Science and Engineering')
    graduation_year = db.Column(db.Integer, default=2026)
    cgpa = db.Column(db.Float, default=8.5)
    target_role_id = db.Column(db.Integer, db.ForeignKey('job_roles.id'), nullable=True)
    target_company_id = db.Column(db.Integer, db.ForeignKey('companies.id'), nullable=True)
    preferred_location = db.Column(db.String(100), default='Bengaluru, Hyderabad, Pune, Remote')
    bio = db.Column(db.Text, default='Aspiring Software Engineer passionate about full-stack development and algorithms.')
    resume_filename = db.Column(db.String(255), nullable=True)
    resume_extracted_text = db.Column(db.Text, nullable=True)
    resume_parsed_data = db.Column(db.Text, nullable=True) # JSON of extracted skills, education, projects, exp
    github_username = db.Column(db.String(100), nullable=True)
    leetcode_username = db.Column(db.String(100), nullable=True)
    linkedin_url = db.Column(db.String(255), nullable=True)
    career_readiness_score = db.Column(db.Float, default=0.0) # 0 to 100%
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    target_role = db.relationship('JobRole', foreign_keys=[target_role_id])
    target_company = db.relationship('Company', foreign_keys=[target_company_id])
    student_skills = db.relationship('StudentSkill', backref='student', cascade='all, delete-orphan')
    validated_skills = db.relationship('ValidatedSkill', backref='student', cascade='all, delete-orphan')
    evidence = db.relationship('StudentSkillEvidence', backref='student', cascade='all, delete-orphan')
    roadmaps = db.relationship('StudentRoadmap', backref='student', cascade='all, delete-orphan')
    upgrade_history = db.relationship('SkillUpgradeHistory', backref='student', cascade='all, delete-orphan')
    assessment_attempts = db.relationship('AssessmentAttempt', backref='student', cascade='all, delete-orphan')
    match_histories = db.relationship('MatchHistory', backref='student', cascade='all, delete-orphan')

# 3. Master Skills
class Skill(db.Model):
    __tablename__ = 'skills'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False, index=True)
    slug = db.Column(db.String(80), unique=True, nullable=False)
    category = db.Column(db.String(50), nullable=False) # 'Languages', 'Frameworks', 'Databases', 'Core CSE', 'Cloud/DevOps', 'AI/ML', 'Tools', 'Soft Skills'
    description = db.Column(db.Text)
    icon = db.Column(db.String(50), default='bi-code-slash')
    difficulty_level = db.Column(db.String(20), default='Intermediate') # Beginner, Intermediate, Advanced

    learning_resources = db.relationship('LearningResource', backref='skill', cascade='all, delete-orphan')
    role_skills = db.relationship('RoleSkill', backref='skill', cascade='all, delete-orphan')
    assessments = db.relationship('SkillAssessment', backref='skill', cascade='all, delete-orphan')

# 4. Student Skills (Mapped Skills)
class StudentSkill(db.Model):
    __tablename__ = 'student_skills'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id', ondelete='CASCADE'), nullable=False)
    skill_id = db.Column(db.Integer, db.ForeignKey('skills.id', ondelete='CASCADE'), nullable=False)
    self_rating = db.Column(db.Integer, default=1) # 1 to 5
    validated_rating = db.Column(db.Integer, default=0) # 0 to 5 (0 means not validated)
    is_validated = db.Column(db.Boolean, default=False)
    source = db.Column(db.String(50), default='resume') # 'resume', 'manual', 'assessment'
    last_assessed_at = db.Column(db.DateTime, nullable=True)

    skill = db.relationship('Skill')
    __table_args__ = (db.UniqueConstraint('student_id', 'skill_id', name='_student_skill_uc'),)

# 5. Validated Skills (Evidence-backed)
class ValidatedSkill(db.Model):
    __tablename__ = 'validated_skills'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id', ondelete='CASCADE'), nullable=False)
    skill_id = db.Column(db.Integer, db.ForeignKey('skills.id', ondelete='CASCADE'), nullable=False)
    proficiency_level = db.Column(db.Integer, nullable=False) # 1 to 5
    badge_name = db.Column(db.String(80), default='Verified Practitioner')
    score_percentage = db.Column(db.Float, default=100.0)
    validated_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    assessment_attempt_id = db.Column(db.Integer, db.ForeignKey('assessment_attempts.id', ondelete='SET NULL'), nullable=True)

    skill = db.relationship('Skill')
    __table_args__ = (db.UniqueConstraint('student_id', 'skill_id', name='_student_validated_skill_uc'),)

# 6. Skill Assessments
class SkillAssessment(db.Model):
    __tablename__ = 'skill_assessments'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    skill_id = db.Column(db.Integer, db.ForeignKey('skills.id', ondelete='CASCADE'), nullable=False)
    category = db.Column(db.String(50), default='Technical')
    assessment_type = db.Column(db.String(30), default='mcq') # 'mcq', 'python_code', 'sql_query'
    target_proficiency = db.Column(db.Integer, default=3) # Target level 1-5 awarded on pass
    passing_percentage = db.Column(db.Float, default=70.0)
    duration_minutes = db.Column(db.Integer, default=15)
    total_questions = db.Column(db.Integer, default=5)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

    questions = db.relationship('AssessmentQuestion', backref='assessment', cascade='all, delete-orphan')
    attempts = db.relationship('AssessmentAttempt', backref='assessment', cascade='all, delete-orphan')

# 7. Assessment Attempts
class AssessmentAttempt(db.Model):
    __tablename__ = 'assessment_attempts'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id', ondelete='CASCADE'), nullable=False)
    assessment_id = db.Column(db.Integer, db.ForeignKey('skill_assessments.id', ondelete='CASCADE'), nullable=False)
    score_percentage = db.Column(db.Float, nullable=False)
    passed = db.Column(db.Boolean, default=False)
    proficiency_awarded = db.Column(db.Integer, default=0)
    time_taken_seconds = db.Column(db.Integer, default=0)
    started_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    completed_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    answers_json = db.Column(db.Text, nullable=True)

    results = db.relationship('AssessmentResult', backref='attempt', cascade='all, delete-orphan')

# 8. Student Skill Evidence
class StudentSkillEvidence(db.Model):
    __tablename__ = 'student_skill_evidence'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id', ondelete='CASCADE'), nullable=False)
    skill_id = db.Column(db.Integer, db.ForeignKey('skills.id', ondelete='CASCADE'), nullable=False)
    evidence_type = db.Column(db.String(30), default='assessment') # 'assessment', 'project', 'coding_test'
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    link_or_ref = db.Column(db.String(255))
    score = db.Column(db.Float, default=0.0)
    verified_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

    skill = db.relationship('Skill')

# 9. Companies
class Company(db.Model):
    __tablename__ = 'companies'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    slug = db.Column(db.String(100), unique=True, nullable=False)
    industry = db.Column(db.String(80), default='Information Technology & Services')
    headquarters = db.Column(db.String(100), default='Bengaluru, India')
    size = db.Column(db.String(50), default='100,000+ employees')
    description = db.Column(db.Text)
    logo_url = db.Column(db.String(255))
    rating = db.Column(db.Float, default=4.0)
    hiring_status = db.Column(db.String(50), default='Actively Hiring for 2026 Batch')
    verified_status = db.Column(db.String(30), default='VERIFIED') # 'VERIFIED', 'NEEDS REVIEW', 'EXPIRED'
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

    links = db.relationship('CompanyLink', backref='company', cascade='all, delete-orphan')
    job_descriptions = db.relationship('JobDescription', backref='company', cascade='all, delete-orphan')

# 10. Job Roles
class JobRole(db.Model):
    __tablename__ = 'job_roles'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), unique=True, nullable=False)
    slug = db.Column(db.String(100), unique=True, nullable=False)
    department = db.Column(db.String(80), default='Engineering')
    experience_level = db.Column(db.String(50), default='Entry Level / Graduate 0-2 yrs')
    description = db.Column(db.Text)
    avg_salary_lpa = db.Column(db.String(30), default='6.5 - 18.0 LPA')
    icon = db.Column(db.String(50), default='bi-terminal')
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

    role_skills = db.relationship('RoleSkill', backref='role', cascade='all, delete-orphan')
    responsibilities = db.relationship('RoleResponsibility', backref='role', cascade='all, delete-orphan', order_by='RoleResponsibility.order_num')
    job_descriptions = db.relationship('JobDescription', backref='role', cascade='all, delete-orphan')

# 11. Role Skills
class RoleSkill(db.Model):
    __tablename__ = 'role_skills'
    id = db.Column(db.Integer, primary_key=True)
    role_id = db.Column(db.Integer, db.ForeignKey('job_roles.id', ondelete='CASCADE'), nullable=False)
    skill_id = db.Column(db.Integer, db.ForeignKey('skills.id', ondelete='CASCADE'), nullable=False)
    importance = db.Column(db.String(20), default='core') # 'critical', 'core', 'preferred'
    required_proficiency = db.Column(db.Integer, default=3) # 1 to 5
    weight = db.Column(db.Float, default=1.0) # 1.0 (preferred), 1.5 (core), 2.0 (critical)

    __table_args__ = (db.UniqueConstraint('role_id', 'skill_id', name='_role_skill_uc'),)

# 12. Role Responsibilities
class RoleResponsibility(db.Model):
    __tablename__ = 'role_responsibilities'
    id = db.Column(db.Integer, primary_key=True)
    role_id = db.Column(db.Integer, db.ForeignKey('job_roles.id', ondelete='CASCADE'), nullable=False)
    responsibility_text = db.Column(db.Text, nullable=False)
    order_num = db.Column(db.Integer, default=1)

# 13. Job Descriptions
class JobDescription(db.Model):
    __tablename__ = 'job_descriptions'
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id', ondelete='CASCADE'), nullable=False)
    role_id = db.Column(db.Integer, db.ForeignKey('job_roles.id', ondelete='CASCADE'), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    source_url = db.Column(db.String(255))
    location = db.Column(db.String(100), default='India / Pan India')
    job_type = db.Column(db.String(50), default='Full-time / Graduate Trainee')
    raw_text = db.Column(db.Text, nullable=False)
    verified_date = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    status = db.Column(db.String(20), default='active')

    required_skills = db.relationship('JobRequirementSkill', backref='job_description', cascade='all, delete-orphan')

# 14. Job Requirement Skills
class JobRequirementSkill(db.Model):
    __tablename__ = 'job_requirement_skills'
    id = db.Column(db.Integer, primary_key=True)
    job_description_id = db.Column(db.Integer, db.ForeignKey('job_descriptions.id', ondelete='CASCADE'), nullable=False)
    skill_id = db.Column(db.Integer, db.ForeignKey('skills.id', ondelete='CASCADE'), nullable=False)
    required_level = db.Column(db.Integer, default=3)
    is_mandatory = db.Column(db.Boolean, default=True)

    skill = db.relationship('Skill')

# 15. Verified Official Company Links
class CompanyLink(db.Model):
    __tablename__ = 'company_links'
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id', ondelete='CASCADE'), nullable=False)
    link_type = db.Column(db.String(50), nullable=False) # 'website', 'career_portal', 'job_openings', 'application_page', 'interview_process', 'candidate_portal'
    url = db.Column(db.String(255), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    status = db.Column(db.String(30), default='VERIFIED') # 'VERIFIED', 'NEEDS REVIEW', 'EXPIRED', 'UNAVAILABLE'
    last_checked_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    http_status = db.Column(db.Integer, default=200)
    notes = db.Column(db.Text)

# 16. Job Sources
class JobSource(db.Model):
    __tablename__ = 'job_sources'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    base_url = db.Column(db.String(255), nullable=False)
    is_official = db.Column(db.Boolean, default=True)
    verification_policy = db.Column(db.Text)

# 17. Learning Resources (Verified Free Educational Resources)
class LearningResource(db.Model):
    __tablename__ = 'learning_resources'
    id = db.Column(db.Integer, primary_key=True)
    skill_id = db.Column(db.Integer, db.ForeignKey('skills.id', ondelete='CASCADE'), nullable=False)
    title = db.Column(db.String(180), nullable=False)
    provider = db.Column(db.String(80), nullable=False) # 'Official Docs', 'YouTube', 'GeeksforGeeks', 'MDN Web Docs', 'W3Schools', etc.
    resource_type = db.Column(db.String(30), default='tutorial') # 'documentation', 'video', 'tutorial', 'course', 'practice'
    url = db.Column(db.String(255), nullable=False)
    difficulty = db.Column(db.String(20), default='Intermediate') # 'Beginner', 'Intermediate', 'Advanced'
    estimated_hours = db.Column(db.Float, default=4.0)
    is_free = db.Column(db.Boolean, default=True)
    is_verified = db.Column(db.Boolean, default=True)
    rating = db.Column(db.Float, default=4.8)

# 18. Student Roadmaps
class StudentRoadmap(db.Model):
    __tablename__ = 'student_roadmaps'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id', ondelete='CASCADE'), nullable=False)
    target_role_id = db.Column(db.Integer, db.ForeignKey('job_roles.id', ondelete='CASCADE'), nullable=False)
    generated_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    status = db.Column(db.String(20), default='active') # 'active', 'completed'
    overall_progress_percentage = db.Column(db.Float, default=0.0)

    target_role = db.relationship('JobRole')
    progress_items = db.relationship('RoadmapProgress', backref='roadmap', cascade='all, delete-orphan')

# 19. Roadmap Progress
class RoadmapProgress(db.Model):
    __tablename__ = 'roadmap_progress'
    id = db.Column(db.Integer, primary_key=True)
    roadmap_id = db.Column(db.Integer, db.ForeignKey('student_roadmaps.id', ondelete='CASCADE'), nullable=False)
    skill_id = db.Column(db.Integer, db.ForeignKey('skills.id', ondelete='CASCADE'), nullable=False)
    status = db.Column(db.String(20), default='not_started') # 'not_started', 'in_progress', 'completed'
    target_proficiency = db.Column(db.Integer, default=3)
    current_proficiency = db.Column(db.Integer, default=1)
    started_at = db.Column(db.DateTime, nullable=True)
    completed_at = db.Column(db.DateTime, nullable=True)

    skill = db.relationship('Skill')
    __table_args__ = (db.UniqueConstraint('roadmap_id', 'skill_id', name='_roadmap_skill_uc'),)

# 20. Skill Upgrade History
class SkillUpgradeHistory(db.Model):
    __tablename__ = 'skill_upgrade_history'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id', ondelete='CASCADE'), nullable=False)
    skill_id = db.Column(db.Integer, db.ForeignKey('skills.id', ondelete='CASCADE'), nullable=False)
    old_proficiency = db.Column(db.Integer, nullable=False)
    new_proficiency = db.Column(db.Integer, nullable=False)
    upgraded_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    reason = db.Column(db.String(200), default='Passed Skill Assessment with validated score')
    assessment_attempt_id = db.Column(db.Integer, db.ForeignKey('assessment_attempts.id', ondelete='SET NULL'), nullable=True)

    skill = db.relationship('Skill')

# 21. Career Path Comparisons
class CareerPathComparison(db.Model):
    __tablename__ = 'career_path_comparisons'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id', ondelete='CASCADE'), nullable=False)
    role1_id = db.Column(db.Integer, db.ForeignKey('job_roles.id'), nullable=False)
    role2_id = db.Column(db.Integer, db.ForeignKey('job_roles.id'), nullable=False)
    role3_id = db.Column(db.Integer, db.ForeignKey('job_roles.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

    role1 = db.relationship('JobRole', foreign_keys=[role1_id])
    role2 = db.relationship('JobRole', foreign_keys=[role2_id])
    role3 = db.relationship('JobRole', foreign_keys=[role3_id])
    results = db.relationship('CareerPathResult', backref='comparison', cascade='all, delete-orphan')

# 22. Career Path Results
class CareerPathResult(db.Model):
    __tablename__ = 'career_path_results'
    id = db.Column(db.Integer, primary_key=True)
    comparison_id = db.Column(db.Integer, db.ForeignKey('career_path_comparisons.id', ondelete='CASCADE'), nullable=False)
    role_id = db.Column(db.Integer, db.ForeignKey('job_roles.id', ondelete='CASCADE'), nullable=False)
    match_percentage = db.Column(db.Float, nullable=False)
    skill_coverage = db.Column(db.Float, nullable=False)
    missing_skills_count = db.Column(db.Integer, default=0)
    estimated_learning_hours = db.Column(db.Float, default=40.0)
    readiness_score = db.Column(db.Float, default=0.0)
    recommendation_text = db.Column(db.Text)

    role = db.relationship('JobRole')

# 23. Assessment Questions
class AssessmentQuestion(db.Model):
    __tablename__ = 'assessment_questions'
    id = db.Column(db.Integer, primary_key=True)
    assessment_id = db.Column(db.Integer, db.ForeignKey('skill_assessments.id', ondelete='CASCADE'), nullable=False)
    question_text = db.Column(db.Text, nullable=False)
    question_type = db.Column(db.String(30), default='mcq') # 'mcq', 'python_code', 'sql_query'
    option_a = db.Column(db.String(255), nullable=True)
    option_b = db.Column(db.String(255), nullable=True)
    option_c = db.Column(db.String(255), nullable=True)
    option_d = db.Column(db.String(255), nullable=True)
    correct_option = db.Column(db.String(10), nullable=True) # 'A', 'B', 'C', 'D'
    explanation = db.Column(db.Text)
    starter_code = db.Column(db.Text, nullable=True)
    test_cases_json = db.Column(db.Text, nullable=True) # JSON test cases for code / SQL
    solution_code = db.Column(db.Text, nullable=True)
    marks = db.Column(db.Integer, default=1)

# 24. Assessment Results (Per Question)
class AssessmentResult(db.Model):
    __tablename__ = 'assessment_results'
    id = db.Column(db.Integer, primary_key=True)
    attempt_id = db.Column(db.Integer, db.ForeignKey('assessment_attempts.id', ondelete='CASCADE'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('assessment_questions.id', ondelete='CASCADE'), nullable=False)
    student_answer = db.Column(db.Text)
    is_correct = db.Column(db.Boolean, default=False)
    marks_awarded = db.Column(db.Integer, default=0)
    execution_output = db.Column(db.Text, nullable=True)

    question = db.relationship('AssessmentQuestion')

# 25. Match History
class MatchHistory(db.Model):
    __tablename__ = 'match_history'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id', ondelete='CASCADE'), nullable=False)
    role_id = db.Column(db.Integer, db.ForeignKey('job_roles.id', ondelete='CASCADE'), nullable=False)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id', ondelete='SET NULL'), nullable=True)
    match_score = db.Column(db.Float, nullable=False) # Composite 0-100%
    tfidf_similarity = db.Column(db.Float, nullable=False)
    skill_coverage_ratio = db.Column(db.Float, nullable=False)
    breakdown_json = db.Column(db.Text, nullable=True) # Matched, missing, gap analysis details
    calculated_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

    role = db.relationship('JobRole')
    company = db.relationship('Company')


# 26. Mock Interview Attempts
class MockInterviewAttempt(db.Model):
    __tablename__ = 'mock_interview_attempts'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id', ondelete='CASCADE'), nullable=False)
    question_key = db.Column(db.String(60), nullable=False)
    question_title = db.Column(db.String(200), nullable=False)
    answer_text = db.Column(db.Text, nullable=False)
    score = db.Column(db.Integer, nullable=False)
    verdict = db.Column(db.String(80), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)


def ensure_schema_upgrades():
    """Safely adds new columns/tables to existing SQLite databases without data loss."""
    db.create_all()
    try:
        from sqlalchemy import text
        result = db.session.execute(text("PRAGMA table_info(students)"))
        existing_cols = {row[1] for row in result.fetchall()}
        migrations = {
            'github_username': "ALTER TABLE students ADD COLUMN github_username VARCHAR(100)",
            'leetcode_username': "ALTER TABLE students ADD COLUMN leetcode_username VARCHAR(100)",
            'linkedin_url': "ALTER TABLE students ADD COLUMN linkedin_url VARCHAR(255)"
        }
        changed = False
        for col, ddl in migrations.items():
            if col not in existing_cols:
                db.session.execute(text(ddl))
                changed = True
        if changed:
            db.session.commit()
    except Exception:
        db.session.rollback()
