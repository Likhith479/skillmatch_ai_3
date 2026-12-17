import unittest
import json
import os
import sys
import tempfile
import shutil

# Ensure project root is in sys.path
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app import create_app
from app.models import (
    db, User, StudentProfile, Skill, StudentSkill, ValidatedSkill,
    Company, JobRole, RoleSkill, CompanyLink, SkillAssessment,
    AssessmentQuestion, AssessmentAttempt, SkillUpgradeHistory,
    MockInterviewAttempt, LearningResource, ensure_schema_upgrades
)
from app.ai.resume_parser import ResumeParser
from app.ai.skill_matcher import SkillMatcher
from app.ai.gap_analyzer import SkillGapAnalyzer
from app.ai.simulator import CareerReadinessSimulator
from app.ai.evaluator import AssessmentEvaluator
from app.ai.ats_scorer import ATSScorer
from app.ai.interview_simulator import InterviewSimulator
from app.services.link_verifier import LinkVerificationEngine
from app.services.certificate_service import CertificateService
from app.services.company_intelligence import CompanyIntelligenceService
from app.services.profile_integrations import ProfileIntegrationService
from app.services.seed_data import seed_database

class TestConfig:
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = 'test-secret-key'
    UPLOAD_FOLDER = os.path.join(PROJECT_ROOT, 'app', 'static', 'uploads')
    WTF_CSRF_ENABLED = False

class SkillMatchAITestSuite(unittest.TestCase):

    def setUp(self):
        self.app = create_app(TestConfig)
        self.client = self.app.test_client()
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()

        # Seed minimal test fixtures
        self.user = User(email='teststudent@skillmatch.ai', full_name='Test Student', role='student')
        self.user.set_password('Password@123')
        db.session.add(self.user)

        self.admin = User(email='testadmin@skillmatch.ai', full_name='Test Admin', role='admin')
        self.admin.set_password('Admin@123')
        db.session.add(self.admin)
        db.session.flush()

        self.role = JobRole(title='Backend Developer', slug='backend-dev', department='Engineering')
        db.session.add(self.role)

        self.comp = Company(name='Infosys', slug='infosys', industry='IT Services')
        db.session.add(self.comp)
        db.session.flush()

        self.student = StudentProfile(
            user_id=self.user.id,
            target_role_id=self.role.id,
            target_company_id=self.comp.id,
            college='NIT',
            branch='CSE',
            cgpa=8.5,
            career_readiness_score=70.0
        )
        db.session.add(self.student)

        self.skill_py = Skill(name='Python', slug='python', category='Languages')
        self.skill_sql = Skill(name='SQL', slug='sql', category='Databases')
        self.skill_docker = Skill(name='Docker', slug='docker', category='Cloud/DevOps')
        db.session.add_all([self.skill_py, self.skill_sql, self.skill_docker])
        db.session.flush()

        # Role Skills
        rs1 = RoleSkill(role_id=self.role.id, skill_id=self.skill_py.id, importance='critical', required_proficiency=4, weight=2.0)
        rs2 = RoleSkill(role_id=self.role.id, skill_id=self.skill_sql.id, importance='core', required_proficiency=3, weight=1.5)
        rs3 = RoleSkill(role_id=self.role.id, skill_id=self.skill_docker.id, importance='preferred', required_proficiency=2, weight=1.0)
        db.session.add_all([rs1, rs2, rs3])

        # Student Skills
        ss1 = StudentSkill(student_id=self.student.id, skill_id=self.skill_py.id, self_rating=4, validated_rating=4, is_validated=True)
        ss2 = StudentSkill(student_id=self.student.id, skill_id=self.skill_sql.id, self_rating=3, validated_rating=2, is_validated=True)
        db.session.add_all([ss1, ss2])

        # Company Link
        cl = CompanyLink(
            company_id=self.comp.id,
            link_type='website',
            url='https://www.infosys.com',
            title='Infosys Website',
            status='VERIFIED',
            http_status=200
        )
        db.session.add(cl)

        # Assessment
        self.assessment = SkillAssessment(
            title='Python Test',
            skill_id=self.skill_py.id,
            category='Languages',
            assessment_type='mcq',
            target_proficiency=4,
            passing_percentage=70.0
        )
        db.session.add(self.assessment)
        db.session.flush()

        self.q1 = AssessmentQuestion(
            assessment_id=self.assessment.id,
            question_text='Is Python interpreted?',
            question_type='mcq',
            option_a='Yes',
            option_b='No',
            correct_option='A',
            marks=1,
            explanation='Python is an interpreted high-level language.'
        )
        db.session.add(self.q1)
        db.session.commit()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        db.engine.dispose()
        self.ctx.pop()

    # 1. DATABASE & MODEL TESTS
    def test_user_password_hashing(self):
        self.assertTrue(self.user.check_password('Password@123'))
        self.assertFalse(self.user.check_password('WrongPass'))

    def test_database_relationships(self):
        student_user = User.query.filter_by(email='teststudent@skillmatch.ai').first()
        self.assertIsNotNone(student_user.student_profile)
        self.assertEqual(student_user.student_profile.college, 'NIT')
        self.assertEqual(len(self.role.role_skills), 3)

    # 2. AUTHENTICATION & SESSION TESTS
    def test_login_success(self):
        res = self.client.post('/auth/login', data={'email': 'teststudent@skillmatch.ai', 'password': 'Password@123'}, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'Welcome back', res.data)

    def test_login_invalid_password(self):
        res = self.client.post('/auth/login', data={'email': 'teststudent@skillmatch.ai', 'password': 'Wrong'}, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'Invalid email address or password', res.data)

    def test_register_new_student(self):
        res = self.client.post('/auth/register', data={
            'full_name': 'New Student',
            'email': 'newstudent@skillmatch.ai',
            'password': 'Password@123',
            'confirm_password': 'Password@123',
            'college': 'VTU',
            'branch': 'CSE',
            'graduation_year': 2026,
            'cgpa': 8.8
        }, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        u = User.query.filter_by(email='newstudent@skillmatch.ai').first()
        self.assertIsNotNone(u)
        self.assertEqual(u.full_name, 'New Student')

    # 3. RESUME PARSER AI TESTS
    def test_resume_parser_skills_and_education(self):
        sample_resume_text = """
        John Doe
        Email: john@test.com | Phone: 987-654-3210
        B.Tech in Computer Science and Engineering, CGPA: 9.1, 2026 Batch
        TECHNICAL SKILLS:
        Python, Java, SQL, Flask, React.js, Docker, Data Structures, Algorithms
        PROJECTS:
        Cloud Microservices Engine using Flask and PostgreSQL.
        """
        parsed = ResumeParser.parse_resume(sample_resume_text)
        self.assertIn('Python', parsed['technical_skills'])
        self.assertIn('SQL', parsed['technical_skills'])
        self.assertIn('Flask', parsed['technical_skills'])
        self.assertEqual(parsed['education']['cgpa'], 9.1)
        self.assertEqual(parsed['education']['graduation_year'], 2026)

    # 4. SKILL MATCHER & EXPLAINABILITY TESTS
    def test_skill_matcher_scoring(self):
        matcher = SkillMatcher()
        skills_map = {
            'Python': {'self_rating': 4, 'validated_rating': 4, 'is_validated': True},
            'SQL': {'self_rating': 3, 'validated_rating': 2, 'is_validated': True}
        }
        role_skills_list = [
            {'name': 'Python', 'importance': 'critical', 'required_proficiency': 4, 'weight': 2.0},
            {'name': 'SQL', 'importance': 'core', 'required_proficiency': 3, 'weight': 1.5},
            {'name': 'Docker', 'importance': 'preferred', 'required_proficiency': 2, 'weight': 1.0}
        ]
        result = matcher.compute_match(
            candidate_text="Backend Python SQL Flask developer",
            student_skills_map=skills_map,
            role_title="Backend Developer",
            role_description="Designs scalable REST APIs and database queries",
            role_skills_list=role_skills_list
        )
        self.assertGreater(result['match_score'], 40.0)
        self.assertEqual(len(result['matched_skills']), 1) # Python
        self.assertEqual(len(result['partial_skills']), 1) # SQL
        self.assertEqual(len(result['missing_skills']), 1) # Docker
        self.assertIn("Backend Developer", result['explanation'])

    # 5. GAP ANALYZER TESTS
    def test_gap_analyzer_prioritization(self):
        matched_breakdown = {
            'missing_skills': [{'name': 'Kubernetes', 'importance': 'critical', 'required_proficiency': 4}],
            'partial_skills': [{'name': 'Flask', 'importance': 'core', 'required_proficiency': 3, 'current_proficiency': 2}]
        }
        gaps = SkillGapAnalyzer.analyze_gaps(matched_breakdown)
        self.assertEqual(len(gaps), 2)
        # Critical missing skill must be High priority
        self.assertEqual(gaps[0]['priority'], 'High')
        self.assertEqual(gaps[0]['skill_name'], 'Kubernetes')

    # 6. SIMULATOR TESTS
    def test_simulator_projection_without_mutation(self):
        sim = CareerReadinessSimulator()
        skills_map = {
            'Python': {'self_rating': 4, 'validated_rating': 4, 'is_validated': True}
        }
        role_skills_list = [
            {'name': 'Python', 'importance': 'critical', 'required_proficiency': 4, 'weight': 2.0},
            {'name': 'Docker', 'importance': 'core', 'required_proficiency': 3, 'weight': 1.5}
        ]
        res = sim.simulate_upgrade(
            current_candidate_text="Python developer",
            current_skills_map=skills_map,
            role_title="Backend Developer",
            role_description="Backend systems",
            role_skills_list=role_skills_list,
            simulated_upgrades={'Docker': 3}
        )
        self.assertTrue(res['is_simulation'])
        self.assertGreater(res['simulated_score'], res['baseline_score'])
        self.assertGreater(res['score_lift'], 0)
        self.assertIn("Simulated Projection only", res['disclaimer'])

    # 7. EVALUATOR TESTS (MCQ, Python Sandbox, SQL)
    def test_evaluate_mcq(self):
        res_correct = AssessmentEvaluator.evaluate_mcq(self.q1, 'A')
        self.assertTrue(res_correct['is_correct'])
        self.assertEqual(res_correct['marks_awarded'], 1)

        res_wrong = AssessmentEvaluator.evaluate_mcq(self.q1, 'B')
        self.assertFalse(res_wrong['is_correct'])
        self.assertEqual(res_wrong['marks_awarded'], 0)

    def test_evaluate_python_code_sandbox(self):
        valid_code = "def add(a, b): return a + b"
        test_cases = json.dumps([
            {"function_name": "add", "inputs": [2, 3], "expected": 5},
            {"function_name": "add", "inputs": [-1, 1], "expected": 0}
        ])
        eval_res = AssessmentEvaluator.evaluate_python_code(valid_code, test_cases)
        self.assertTrue(eval_res['passed'])
        self.assertEqual(eval_res['score_percentage'], 100.0)

    def test_evaluate_python_code_security_block(self):
        bad_code = "import os; print(os.listdir('.'))"
        eval_res = AssessmentEvaluator.evaluate_python_code(bad_code, "[]")
        self.assertFalse(eval_res['passed'])
        self.assertIn("Security Notice", eval_res['output'])

    def test_evaluate_sql_query_in_memory(self):
        user_query = "SELECT name, salary FROM employees WHERE department = 'Engineering' AND salary > 80000 ORDER BY salary DESC;"
        solution_query = "SELECT name, salary FROM employees WHERE department = 'Engineering' AND salary > 80000 ORDER BY salary DESC;"
        eval_res = AssessmentEvaluator.evaluate_sql_query(user_query, "", solution_query)
        self.assertTrue(eval_res['passed'])
        self.assertEqual(eval_res['score_percentage'], 100.0)

    # 8. LINK VERIFIER TESTS
    def test_link_verifier_official_whitelist(self):
        # Whitelisted domain
        res_official = LinkVerificationEngine.verify_link('https://www.infosys.com', company_slug='infosys')
        self.assertEqual(res_official['status'], 'VERIFIED')
        self.assertTrue(res_official['is_official'])

        # Unauthorized domain for Infosys
        res_unauth = LinkVerificationEngine.verify_link('https://fake-infosys-portal.net', company_slug='infosys')
        self.assertEqual(res_unauth['status'], 'NEEDS REVIEW')
        self.assertFalse(res_unauth['is_official'])

        # Unavailable interview notice
        res_unavail = LinkVerificationEngine.verify_link('#unavailable', company_slug='wipro', link_type='interview_process')
        self.assertEqual(res_unavail['status'], 'UNAVAILABLE')
        self.assertEqual(res_unavail['notes'], LinkVerificationEngine.UNAVAILABLE_INTERVIEW_NOTICE)

    # 9. ROUTE INTEGRATION TESTS
    def test_public_routes(self):
        routes = ['/', '/explore', '/methodology', '/api/health', '/auth/login', '/auth/register', '/companies', f'/companies/{self.comp.id}', '/companies/roles', f'/companies/roles/{self.role.id}']
        for r in routes:
            res = self.client.get(r)
            self.assertEqual(res.status_code, 200, f"Route {r} failed with status {res.status_code}")

    def test_authenticated_student_routes(self):
        # Login first
        self.client.post('/auth/login', data={'email': 'teststudent@skillmatch.ai', 'password': 'Password@123'})

        routes = [
            '/dashboard/',
            '/dashboard/api/chart-data',
            '/resume/',
            '/tracker/',
            '/gap-analysis/',
            '/roadmap/',
            '/validation/',
            f'/validation/take/{self.assessment.id}',
            '/validation/history',
            '/career/compare',
            '/career/simulator',
            '/placement/',
            '/auth/profile'
        ]
        for r in routes:
            res = self.client.get(r)
            self.assertEqual(res.status_code, 200, f"Authenticated route {r} failed with status {res.status_code}")

    def test_admin_route_protection(self):
        # Unauthenticated access to /admin must redirect
        res = self.client.get('/admin/', follow_redirects=False)
        self.assertEqual(res.status_code, 302)

        # Login as student (non-admin) should be forbidden/redirected
        self.client.post('/auth/login', data={'email': 'teststudent@skillmatch.ai', 'password': 'Password@123'})
        res_student = self.client.get('/admin/', follow_redirects=True)
        self.assertIn(b'Administrator privileges required', res_student.data)

        # Login as admin should succeed
        self.client.get('/auth/logout')
        self.client.post('/auth/login', data={'email': 'testadmin@skillmatch.ai', 'password': 'Admin@123'})
        res_admin = self.client.get('/admin/')
        self.assertEqual(res_admin.status_code, 200)

    # 10. REALISM FEATURE TESTS (ATS, SIMULATOR, CERTIFICATES, INTELLIGENCE, PROFILES, SANDBOX PERSISTENCE)
    def test_ats_scorer_zero_metric_guard_and_target_keywords(self):
        sparse_text = "Basic candidate seeking software role without numbers or portfolio links."
        sparse_audit = ATSScorer.audit_resume(sparse_text, {}, target_role_skills=['Python', 'SQL', 'Docker'])
        joined_strengths = " ".join(sparse_audit['strengths'])
        self.assertNotIn("Included 0 quantifiable", joined_strengths)
        self.assertIn("Docker", sparse_audit['missing_target_keywords'])

        strong_text = """
        Jane Doe | jane@example.com | +91-9876543210 | github.com/janedoe | linkedin.com/in/janedoe
        EDUCATION: B.Tech CSE 2026
        TECHNICAL SKILLS: Python, SQL, Flask, Docker, Redis, REST API, Algorithms
        PROJECTS: Architected scalable payment service and reduced API latency by 45% across 10k req/s.
        EXPERIENCE: Engineered automated CI/CD pipeline saving 8 hours per sprint.
        CERTIFICATIONS: AWS Certified Developer
        """
        strong_audit = ATSScorer.audit_resume(strong_text, {'email': 'jane@example.com'}, target_role_skills=['Python', 'SQL', 'Docker'])
        self.assertGreater(strong_audit['overall_score'], sparse_audit['overall_score'])
        self.assertEqual(strong_audit['missing_target_keywords'], [])

    def test_interview_simulator_tfidf_and_persistence(self):
        brief = InterviewSimulator.evaluate_response('dsa_cycle', 'Use pointers')
        self.assertEqual(brief['verdict'], 'Insufficient Depth')

        detailed = InterviewSimulator.evaluate_response(
            'backend_idempotency',
            'Require a client UUID idempotency key stored in Redis or PostgreSQL to replay duplicate retry requests safely. '
            'Use database atomic SQL transactions with SELECT FOR UPDATE row locks to eliminate race conditions, '
            'and store currency as integer paise instead of float. This trades slightly higher write latency for zero double-spend failures.'
        )
        self.assertGreaterEqual(detailed['score'], 65)
        self.assertGreater(detailed['tfidf_similarity'], 5.0)
        self.assertIn('idempotency', detailed['matched_keywords'])

        self.client.post('/auth/login', data={'email': 'teststudent@skillmatch.ai', 'password': 'Password@123'})
        resp = self.client.post(
            '/placement/simulator/evaluate',
            json={'question_key': 'backend_idempotency', 'answer': 'Use idempotency key with Redis atomic lock and integer paise to prevent duplicate retry race conditions in O(1) lookup time.'}
        )
        self.assertEqual(resp.status_code, 200)
        payload = resp.get_json()
        self.assertTrue(payload.get('saved'))
        self.assertEqual(MockInterviewAttempt.query.filter_by(student_id=self.student.id).count(), 1)

    def test_certificate_checksum_and_public_verify(self):
        cert_id = CertificateService.generate_cert_id(1)
        self.assertEqual(CertificateService.parse_cert_id(cert_id), 1)
        # Tampered checksum must fail verification
        tampered = cert_id[:-6] + 'AAAAAA'
        self.assertIsNone(CertificateService.parse_cert_id(tampered))

        qr_uri = CertificateService.generate_qr_data_uri(f"https://example.com/verify/{cert_id}")
        self.assertTrue(qr_uri.startswith("data:image/png;base64,"))

        # Lookup page & invalid cert IDs must not 500
        res_lookup = self.client.get('/validation/verify')
        self.assertEqual(res_lookup.status_code, 200)
        res_invalid = self.client.get('/validation/verify/INVALID-123')
        self.assertEqual(res_invalid.status_code, 404)
        res_root_invalid = self.client.get('/verify/SM-CERT-2026-0001-BADBAD', follow_redirects=True)
        self.assertEqual(res_root_invalid.status_code, 404)

    def test_company_intelligence_19_employers_and_project_recommendations(self):
        all_projects = CompanyIntelligenceService.get_all_projects()
        slugs = {p['company_slug'] for p in all_projects}
        for required_slug in ['flipkart', 'razorpay', 'google', 'microsoft', 'amazon', 'cognizant', 'cred-(dreamplug-tech)', 'paytm', 'jio', 'ibm', 'capgemini']:
            self.assertIn(required_slug, slugs)

        rec = CompanyIntelligenceService.recommend_for_student(
            company_slug='cred-(dreamplug-tech)',
            company_name='CRED',
            role_title='Backend Developer',
            missing_skills=[{'name': 'Redis'}, {'name': 'SQL'}],
            partial_skills=[{'name': 'Docker'}]
        )
        self.assertIn('recommended_project', rec)
        self.assertIn('focus_area', rec)
        self.assertIn('ctc_range', rec)
        self.assertTrue(rec['recommended_project'].get('title'))

        res_proj = self.client.get('/companies/projects')
        self.assertEqual(res_proj.status_code, 200)
        self.assertIn(b'CRED', res_proj.data)

    def test_profile_integration_honest_defaults_and_handle_extraction(self):
        gh_empty = ProfileIntegrationService.get_github_metrics("")
        self.assertEqual(gh_empty['status_mode'], 'NOT_LINKED')
        self.assertEqual(gh_empty['public_repos'], 0)
        self.assertFalse(gh_empty['is_verified'])

        lc_empty = ProfileIntegrationService.get_leetcode_metrics(None)
        self.assertEqual(lc_empty['status_mode'], 'NOT_LINKED')
        self.assertEqual(lc_empty['total_solved'], 0)

        handles = ProfileIntegrationService.extract_handles_from_resume(
            "Links: https://github.com/Likhith479 | https://leetcode.com/u/likhith_dsa | https://linkedin.com/in/likhith-n"
        )
        self.assertEqual(handles['github'], 'Likhith479')
        self.assertEqual(handles['leetcode'], 'likhith_dsa')
        self.assertIn('linkedin.com/in/likhith-n', handles['linkedin_url'])

    def test_coding_and_sql_sandbox_submit_certification(self):
        code_ass = SkillAssessment(
            title='Python Lab Test',
            skill_id=self.skill_docker.id,
            category='Languages',
            assessment_type='python_code',
            target_proficiency=4,
            passing_percentage=70.0
        )
        sql_ass = SkillAssessment(
            title='SQL Lab Test',
            skill_id=self.skill_sql.id,
            category='Databases',
            assessment_type='sql_query',
            target_proficiency=4,
            passing_percentage=70.0
        )
        db.session.add_all([code_ass, sql_ass])
        db.session.flush()

        q_code = AssessmentQuestion(
            assessment_id=code_ass.id,
            question_text='Write add(a, b)',
            question_type='python_code',
            test_cases_json=json.dumps([{"function_name": "add", "inputs": [2, 3], "expected": 5}]),
            marks=5
        )
        q_sql = AssessmentQuestion(
            assessment_id=sql_ass.id,
            question_text='Filter engineers above 80k',
            question_type='sql_query',
            solution_code="SELECT name, salary FROM employees WHERE department = 'Engineering' AND salary > 80000 ORDER BY salary DESC;",
            marks=5
        )
        db.session.add_all([q_code, q_sql])
        db.session.commit()

        self.client.post('/auth/login', data={'email': 'teststudent@skillmatch.ai', 'password': 'Password@123'})

        # Submit Python Coding Challenge
        res_code = self.client.post('/validation/code-runner', json={
            'code': 'def add(a, b):\n    return a + b',
            'assessment_id': code_ass.id,
            'submit': True
        })
        self.assertEqual(res_code.status_code, 200)
        code_data = res_code.get_json()
        self.assertTrue(code_data['submitted'])
        self.assertTrue(code_data['passed'])
        self.assertIn('cert_id', code_data)

        # Verify generated certificate route & public verify endpoint
        res_cert = self.client.get(code_data['certificate_url'])
        self.assertEqual(res_cert.status_code, 200)
        res_pub_v = self.client.get(f"/verify/{code_data['cert_id']}", follow_redirects=True)
        self.assertEqual(res_pub_v.status_code, 200)
        self.assertIn(code_data['cert_id'].encode(), res_pub_v.data)

        # Submit SQL Challenge
        res_sql = self.client.post('/validation/sql-runner', json={
            'query': "SELECT name, salary FROM employees WHERE department = 'Engineering' AND salary > 80000 ORDER BY salary DESC;",
            'assessment_id': sql_ass.id,
            'submit': True
        })
        self.assertEqual(res_sql.status_code, 200)
        sql_data = res_sql.get_json()
        self.assertTrue(sql_data['submitted'])
        self.assertTrue(sql_data['passed'])

    def test_tpo_admin_export_filters_and_link_reporting(self):
        self.client.post('/auth/login', data={'email': 'teststudent@skillmatch.ai', 'password': 'Password@123'})
        link = CompanyLink.query.filter_by(company_id=self.comp.id).first()
        res_flag = self.client.post(f'/companies/links/{link.id}/report', data={'issue_type': '404 / Dead Link'}, follow_redirects=True)
        self.assertEqual(res_flag.status_code, 200)
        db.session.refresh(link)
        self.assertEqual(link.status, 'NEEDS REVIEW')

        self.client.get('/auth/logout')
        self.client.post('/auth/login', data={'email': 'testadmin@skillmatch.ai', 'password': 'Admin@123'})

        # Admin index should show flagged queue and CSV filter form
        res_idx = self.client.get('/admin/')
        self.assertEqual(res_idx.status_code, 200)
        self.assertIn(b'Flagged by student', res_idx.data)

        # CSV Export with matching CGPA filter includes Test Student
        res_csv_in = self.client.get('/admin/export/eligible-students?min_cgpa=8.0')
        self.assertEqual(res_csv_in.status_code, 200)
        self.assertIn('text/csv', res_csv_in.content_type)
        self.assertIn(b'Test Student', res_csv_in.data)

        # CSV Export with higher CGPA filter excludes CGPA 8.5
        res_csv_out = self.client.get('/admin/export/eligible-students?min_cgpa=9.5')
        self.assertEqual(res_csv_out.status_code, 200)
        self.assertNotIn(b'Test Student', res_csv_out.data)

    def test_resume_cgpa_variants_and_no_fabricated_defaults(self):
        cgpa_samples = [
            ("B.Tech CSE, CGPA: 9.2", 9.2),
            ("Bachelor of Technology — CGPA - 9.45", 9.45),
            ("B.Tech Information Science | 9.35 / 10", 9.35),
            ("B.Tech Computer Science, 9.6 CGPA", 9.6),
            ("B.Tech CSE (2022 - 2026) | CGPA (Overall): 9.18", 9.18),
            ("B.Tech CSE\nCGPA\n9.5", 9.5),
            ("Class 10 CBSE 9.9 CGPA\nB.Tech Computer Science Engineering 2022 - 2026, CGPA: 9.12", 9.12),
            ("Year | Degree | Institute | CGPA\n2026 | B.Tech CSE | RVCE | 9.4", 9.4),
            ("B.Tech CSE | CGPA: 9", 9.0),
            ("B.E./B.Tech in Computer Science\nMIT Mysore | CGPA: 9+ / 10", 9.0),
            ("Computer Science student with 9+ CGPA.", 9.0),
        ]
        for txt, expected_cgpa in cgpa_samples:
            parsed = ResumeParser.parse_resume(txt)
            self.assertEqual(parsed['education']['cgpa'], expected_cgpa, f"Failed on sample: {txt!r}")

        # Resume WITHOUT projects, experience, certifications, or CGPA must NOT fabricate 8.2/defaults,
        # and 'Backend' must NOT falsely match 'B.E.' degree
        minimal = ResumeParser.parse_resume("Ravi Rao\nBackend Developer learning Python and SQL.\nGrade 10 Science Student.")
        self.assertIsNone(minimal['education']['cgpa'])
        self.assertEqual(minimal['education']['degree'], 'Not detected')
        self.assertEqual(minimal['education']['institution'], 'Not detected')
        self.assertEqual(minimal['projects'], [])
        self.assertEqual(minimal['experience'], [])
        self.assertEqual(minimal['certifications'], [])

    def test_resume_upload_pdf_and_results_rendering(self):
        import io
        import pymupdf

        tmp_uploads = tempfile.mkdtemp()
        self.app.config['UPLOAD_FOLDER'] = tmp_uploads
        try:
            # Add 'C' and 'JavaScript' skills in DB to verify alias matching never maps 'c' -> 'javascript'
            sk_c = Skill(name='C', slug='c-lang', category='Languages')
            sk_js = Skill(name='JavaScript', slug='javascript', category='Languages')
            db.session.add_all([sk_c, sk_js])
            db.session.commit()

            self.client.post('/auth/login', data={'email': 'teststudent@skillmatch.ai', 'password': 'Password@123'})

            # Build real PDF binary via PyMuPDF with 9.45 CGPA and C skill
            doc = pymupdf.open()
            page = doc.new_page()
            pdf_lines = (
                "Ananya Sharma | ananya9@test.dev | +91-9876543210\n"
                "GitHub: https://github.com/ananyademo | LinkedIn: https://linkedin.com/in/ananyademo\n"
                "EDUCATION\n"
                "B.Tech in Computer Science and Engineering | RV College of Engineering\n"
                "2022 - 2026 | CGPA - 9.45 / 10\n"
                "TECHNICAL SKILLS\n"
                "Python, C, SQL, Flask, Git\n"
                "PROJECTS\n"
                "1. Order Ledger Service\n"
                "- Built REST API handling 5k req/s and reduced p95 latency by 35%.\n"
                "EXPERIENCE\n"
                "Backend Engineering Intern | CloudPay Systems (Summer 2025)\n"
                "CERTIFICATIONS\n"
                "- OCI Foundations Associate\n"
            )
            page.insert_text((50, 50), pdf_lines, fontsize=11)
            pdf_bytes = doc.tobytes()
            doc.close()

            res = self.client.post(
                '/resume/upload',
                data={'resume_file': (io.BytesIO(pdf_bytes), 'candidate_9_45.pdf')},
                content_type='multipart/form-data',
                follow_redirects=True
            )
            self.assertEqual(res.status_code, 200)
            self.assertIn(b'ATS Resume Screener Score', res.data)
            self.assertIn(b'9.45', res.data)
            self.assertNotIn(b'8.2', res.data)
            self.assertIn(b'Order Ledger Service', res.data)
            self.assertNotIn(b'Full-Stack E-Commerce Portal', res.data)
            self.assertIn(b'+ Add "Docker"', res.data)

            db.session.refresh(self.student)
            self.assertEqual(self.student.cgpa, 9.45)
            # Confirm 'C' matched cleanly while 'JavaScript' was NOT spuriously added from substring 'c'
            st_skill_names = {ss.skill.name for ss in StudentSkill.query.filter_by(student_id=self.student.id).all()}
            self.assertIn('C', st_skill_names)
            self.assertNotIn('JavaScript', st_skill_names)
            # Confirm profile & admin export reflect updated 9.45 CGPA
            prof_res = self.client.get('/auth/profile')
            self.assertEqual(prof_res.status_code, 200)
            self.assertIn(b'9.45', prof_res.data)
        finally:
            shutil.rmtree(tmp_uploads, ignore_errors=True)

    def test_non_resume_sheet_rejected_and_strong_ats_calibration(self):
        from app.ai.ats_scorer import ATSScorer
        from app.services.profile_integrations import ProfileIntegrationService

        self.client.post('/auth/login', data={'email': 'teststudent@skillmatch.ai', 'password': 'Password@123'})
        sheet_text = (
            "Quarter 1 Inventory & Store Audit Sheet\n"
            "Item Qty Price Vendor Remarks\n"
            "A4 Paper Bundle 12 240 OfficeMart Delivered\n"
            "Whiteboard Marker 30 35 StationeryHub Pending\n"
            "Total Invoice Amount 3930 Due Friday"
        )
        res = self.client.post(
            '/resume/upload',
            data={'resume_text': sheet_text},
            follow_redirects=True
        )
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'does not appear to be a valid resume', res.data)
        self.assertNotIn(b'ATS Resume Screener Score', res.data)

        strong_resume = (
            "AARAV MEHTA\n"
            "aarav.mehta@campus.edu | +91-9876543210 | github.com/aarav.mehta | linkedin.com/in/aarav.mehta | leetcode.com/u/aarav.mehta\n"
            "EDUCATION\n"
            "B.Tech Computer Science & Engineering | RVCE (2022 - 2026) | CGPA: 9.25 / 10\n"
            "TECHNICAL SKILLS\n"
            "Python, Flask, SQL, PostgreSQL, Docker, Redis, Git, Data Structures, Algorithms, REST API\n"
            "PROJECTS\n"
            "1. Engineered a Flash-Sale Inventory API using Python, Flask, Redis, and PostgreSQL handling 5,000+ requests/min and reducing latency by 42%.\n"
            "2. Created an Automated Resume Screener with Scikit-Learn achieving 99.2% uptime and 3x faster throughput.\n"
            "3. Designed a Distributed Task Queue with Docker and unit testing (PyTest), cutting failure rates by 35%.\n"
            "CERTIFICATIONS\n"
            "AWS Cloud Practitioner, LeetCode 250+ problems solved."
        )
        parsed = ResumeParser.parse_resume(strong_resume)
        ok_doc, _, _ = ResumeParser.validate_resume_document(strong_resume, parsed)
        self.assertTrue(ok_doc)
        ats = ATSScorer.audit_resume(strong_resume, parsed, target_role_skills=['Python', 'Flask', 'SQL', 'Docker'])
        self.assertGreaterEqual(ats['overall_score'], 85.0)
        handles = ProfileIntegrationService.extract_handles_from_resume(strong_resume)
        self.assertEqual(handles['github'], 'aarav.mehta')
        self.assertEqual(handles['leetcode'], 'aarav.mehta')
        self.assertIn('aarav.mehta', handles['linkedin_url'])
        self.assertEqual(ProfileIntegrationService._clean_handle('https://github.com/octocat/', 'github.com'), 'octocat')

    def test_pdf_hyperlink_annotations_extract_github_and_leetcode(self):
        import io
        import pymupdf

        tmp_uploads = tempfile.mkdtemp()
        self.app.config['UPLOAD_FOLDER'] = tmp_uploads
        try:
            self.student.github_username = 'old-handle'
            db.session.commit()
            self.client.post('/auth/login', data={'email': 'teststudent@skillmatch.ai', 'password': 'Password@123'})

            doc = pymupdf.open()
            page = doc.new_page()
            page.insert_text((50, 50), "AYUSH DEMO\n93594 86070 | ayush@test.edu\nLinkedin | Github | leetcode\nEDUCATION\nB.E Computer Science\nSKILLS\nPython, Flask, SQL, React\nPROJECTS\nBuilt YThub MERN app improving productivity by 40%.", fontsize=11)
            page.insert_link({"kind": pymupdf.LINK_URI, "from": pymupdf.Rect(50, 70, 120, 90), "uri": "https://www.linkedin.com/in/ayush-demo"})
            page.insert_link({"kind": pymupdf.LINK_URI, "from": pymupdf.Rect(130, 70, 190, 90), "uri": "https://github.com/ayush-gh"})
            page.insert_link({"kind": pymupdf.LINK_URI, "from": pymupdf.Rect(200, 70, 260, 90), "uri": "https://leetcode.com/u/ayush-lc"})
            pdf_bytes = doc.tobytes()
            doc.close()

            res = self.client.post(
                '/resume/upload',
                data={'resume_file': (io.BytesIO(pdf_bytes), 'hyperlink_resume.pdf')},
                content_type='multipart/form-data',
                follow_redirects=True
            )
            self.assertEqual(res.status_code, 200)
            db.session.refresh(self.student)
            self.assertEqual(self.student.github_username, 'ayush-gh')
            self.assertEqual(self.student.leetcode_username, 'ayush-lc')
            self.assertIn('ayush-demo', self.student.linkedin_url)
        finally:
            shutil.rmtree(tmp_uploads, ignore_errors=True)

    def test_verified_resume_optimizer_adds_only_proven_data(self):
        from app.ai.resume_optimizer import VerifiedResumeOptimizer
        from app.models import SkillAssessment, AssessmentAttempt
        from app.services.certificate_service import CertificateService

        self.client.post('/auth/login', data={'email': 'teststudent@skillmatch.ai', 'password': 'Password@123'})

        # Upload minimal factual resume containing passive verb and missing Docker
        base_resume = (
            "Priya Nair | priya@campus.edu | +91-9876501234\n"
            "EDUCATION\n"
            "B.E Computer Science | RVCE (2022 - 2026) | CGPA: 8.9 / 10\n"
            "TECHNICAL SKILLS\n"
            "Python, SQL\n"
            "PROJECTS\n"
            "1. Library Management API\n"
            "- Worked on backend REST routes using Python and SQLite."
        )
        up = self.client.post('/resume/upload', data={'resume_text': base_resume}, follow_redirects=True)
        self.assertEqual(up.status_code, 200)

        # Grant a real Verified Assessment for 'Flask' and keep 'Docker' unverified on role
        flask_sk = Skill.query.filter_by(name='Flask').first()
        if not flask_sk:
            flask_sk = Skill(name='Flask', slug='flask-opt', category='Frameworks')
            db.session.add(flask_sk)
        docker_sk = Skill.query.filter_by(name='Docker').first()
        if not docker_sk:
            docker_sk = Skill(name='Docker', slug='docker-opt', category='Cloud/DevOps')
            db.session.add(docker_sk)
        db.session.flush()
        if not RoleSkill.query.filter_by(role_id=self.role.id, skill_id=flask_sk.id).first():
            db.session.add(RoleSkill(role_id=self.role.id, skill_id=flask_sk.id, required_proficiency=3, importance='core', weight=1.5))
        if not RoleSkill.query.filter_by(role_id=self.role.id, skill_id=docker_sk.id).first():
            db.session.add(RoleSkill(role_id=self.role.id, skill_id=docker_sk.id, required_proficiency=3, importance='critical', weight=2.0))
        assess = SkillAssessment(title='Flask Check', skill_id=flask_sk.id, assessment_type='mcq', passing_percentage=70.0)
        db.session.add(assess)
        db.session.flush()
        attempt = AssessmentAttempt(student_id=self.student.id, assessment_id=assess.id, score_percentage=90.0, passed=True, proficiency_awarded=4)
        db.session.add(attempt)
        db.session.flush()
        db.session.add(ValidatedSkill(
            student_id=self.student.id, skill_id=flask_sk.id, proficiency_level=4,
            badge_name='Verified Senior Specialist', score_percentage=90.0, assessment_attempt_id=attempt.id
        ))
        db.session.commit()

        cert_id = CertificateService.generate_cert_id(attempt.id)

        opt_page = self.client.get('/resume/optimizer')
        self.assertEqual(opt_page.status_code, 200)
        self.assertIn(b'Verified-Only Resume Optimizer', opt_page.data)
        self.assertIn(cert_id.encode('utf-8'), opt_page.data)
        self.assertIn(b'Docker', opt_page.data)  # Shown inside Blocked Unverified Skills card

        dl = self.client.get('/resume/optimizer/download')
        self.assertEqual(dl.status_code, 200)
        dl_text = dl.data.decode('utf-8')
        self.assertIn('Flask', dl_text)  # Verified skill included
        self.assertIn(cert_id, dl_text)  # Proof included
        self.assertIn('Implemented backend REST routes', dl_text)  # Passive 'Worked on' improved
        self.assertNotIn('Docker', dl_text)  # Unverified skill strictly blocked from resume text


class FreshDatabaseSeedTest(unittest.TestCase):
    def test_fresh_db_seed_and_schema_upgrade_idempotent(self):
        class FreshConfig:
            TESTING = True
            SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
            SQLALCHEMY_TRACK_MODIFICATIONS = False
            SECRET_KEY = 'fresh-seed-secret'
            UPLOAD_FOLDER = os.path.join(PROJECT_ROOT, 'app', 'static', 'uploads')
            WTF_CSRF_ENABLED = False

        fresh_app = create_app(FreshConfig)
        ctx = fresh_app.app_context()
        ctx.push()
        try:
            ensure_schema_upgrades()
            seed_database()
            # Calling twice verifies idempotency
            seed_database()

            self.assertGreaterEqual(Company.query.count(), 19)
            self.assertGreaterEqual(JobRole.query.count(), 10)
            self.assertGreaterEqual(Skill.query.count(), 40)
            self.assertGreaterEqual(LearningResource.query.count(), 35)
            self.assertGreaterEqual(SkillAssessment.query.count(), 6)
            self.assertGreaterEqual(AssessmentAttempt.query.count(), 2)
            cred_comp = Company.query.filter_by(slug='cred-(dreamplug-tech)').first()
            self.assertIsNotNone(cred_comp)
            cred_web = CompanyLink.query.filter_by(company_id=cred_comp.id, link_type='website').first()
            self.assertEqual(cred_web.status, 'VERIFIED')
        finally:
            db.session.remove()
            db.drop_all()
            db.engine.dispose()
            ctx.pop()

if __name__ == '__main__':
    unittest.main()
