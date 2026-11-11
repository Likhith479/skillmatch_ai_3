import unittest
import json
import os
import sys

# Ensure project root is in sys.path
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app import create_app
from app.models import (
    db, User, StudentProfile, Skill, StudentSkill, ValidatedSkill,
    Company, JobRole, RoleSkill, CompanyLink, SkillAssessment,
    AssessmentQuestion, AssessmentAttempt, SkillUpgradeHistory
)
from app.ai.resume_parser import ResumeParser
from app.ai.skill_matcher import SkillMatcher
from app.ai.gap_analyzer import SkillGapAnalyzer
from app.ai.simulator import CareerReadinessSimulator
from app.ai.evaluator import AssessmentEvaluator
from app.services.link_verifier import LinkVerificationEngine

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

if __name__ == '__main__':
    unittest.main()
