import datetime
import json
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, g
from app.routes.auth import login_required
from app.models import (
    db, Skill, StudentSkill, ValidatedSkill, SkillAssessment,
    AssessmentQuestion, AssessmentAttempt, AssessmentResult,
    SkillUpgradeHistory, StudentSkillEvidence
)
from app.ai.evaluator import AssessmentEvaluator
from app.ai.skill_matcher import SkillMatcher
from app.services.certificate_service import CertificateService

validation_bp = Blueprint('validation', __name__)


def _record_assessment_outcome(student, assessment, score_pct, passed, answers_payload, time_taken=120, results_detail=None):
    """
    Shared handler for MCQ, Python coding, and SQL query assessments.
    Records the AssessmentAttempt and, ONLY upon passing, upgrades StudentSkill,
    ValidatedSkill, SkillUpgradeHistory, StudentSkillEvidence, and career_readiness_score.
    """
    now = datetime.datetime.utcnow()

    attempt = AssessmentAttempt(
        student_id=student.id,
        assessment_id=assessment.id,
        score_percentage=score_pct,
        passed=passed,
        proficiency_awarded=assessment.target_proficiency if passed else 0,
        time_taken_seconds=time_taken,
        started_at=now - datetime.timedelta(seconds=time_taken),
        completed_at=now,
        answers_json=json.dumps(answers_payload)
    )
    db.session.add(attempt)
    db.session.flush()

    if results_detail:
        for rd in results_detail:
            db.session.add(AssessmentResult(
                attempt_id=attempt.id,
                question_id=rd['question_id'],
                student_answer=rd['student_answer'],
                is_correct=rd['is_correct'],
                marks_awarded=rd['marks_awarded'],
                execution_output=rd.get('explanation', '')
            ))

    old_proficiency = 0
    new_proficiency = 0

    if passed and assessment.skill:
        target_skill = assessment.skill
        st_sk = StudentSkill.query.filter_by(student_id=student.id, skill_id=target_skill.id).first()
        if not st_sk:
            st_sk = StudentSkill(
                student_id=student.id,
                skill_id=target_skill.id,
                self_rating=assessment.target_proficiency,
                validated_rating=assessment.target_proficiency,
                is_validated=True,
                source='assessment',
                last_assessed_at=now
            )
            db.session.add(st_sk)
            old_proficiency = 0
            new_proficiency = assessment.target_proficiency
        else:
            old_proficiency = st_sk.validated_rating or 0
            new_proficiency = max(old_proficiency, assessment.target_proficiency)
            st_sk.validated_rating = new_proficiency
            st_sk.is_validated = True
            st_sk.last_assessed_at = now

        val_sk = ValidatedSkill.query.filter_by(student_id=student.id, skill_id=target_skill.id).first()
        badge = 'Verified Senior Specialist' if new_proficiency >= 4 else 'Verified Practitioner'
        if not val_sk:
            val_sk = ValidatedSkill(
                student_id=student.id,
                skill_id=target_skill.id,
                proficiency_level=new_proficiency,
                badge_name=badge,
                score_percentage=score_pct,
                validated_at=now,
                assessment_attempt_id=attempt.id
            )
            db.session.add(val_sk)
        else:
            val_sk.proficiency_level = max(val_sk.proficiency_level, new_proficiency)
            val_sk.badge_name = badge
            val_sk.score_percentage = max(val_sk.score_percentage, score_pct)
            val_sk.validated_at = now
            val_sk.assessment_attempt_id = attempt.id

        db.session.add(SkillUpgradeHistory(
            student_id=student.id,
            skill_id=target_skill.id,
            old_proficiency=old_proficiency,
            new_proficiency=new_proficiency,
            upgraded_at=now,
            reason=f"Passed '{assessment.title}' with {score_pct}% score",
            assessment_attempt_id=attempt.id
        ))

        cert_id = CertificateService.generate_cert_id(attempt.id)
        evidence_type = 'coding_test' if assessment.assessment_type in ('python_code', 'sql_query') else 'assessment'
        db.session.add(StudentSkillEvidence(
            student_id=student.id,
            skill_id=target_skill.id,
            evidence_type=evidence_type,
            title=assessment.title,
            description=f"Verified passing score {score_pct}% ({assessment.assessment_type})",
            link_or_ref=cert_id,
            score=score_pct,
            verified_at=now
        ))

        if student.target_role:
            all_st_skills = StudentSkill.query.filter_by(student_id=student.id).all()
            skills_map = {ss.skill.name: {
                'self_rating': ss.self_rating,
                'validated_rating': ss.validated_rating,
                'is_validated': ss.is_validated
            } for ss in all_st_skills}
            role_skills_list = [{
                'name': rs.skill.name,
                'importance': rs.importance,
                'required_proficiency': rs.required_proficiency,
                'weight': rs.weight
            } for rs in student.target_role.role_skills]
            matcher = SkillMatcher()
            res = matcher.compute_match(
                candidate_text=f"{student.bio or ''} {student.resume_extracted_text or ''}",
                student_skills_map=skills_map,
                role_title=student.target_role.title,
                role_description=student.target_role.description or "",
                role_skills_list=role_skills_list
            )
            student.career_readiness_score = res['match_score']

    db.session.commit()
    return attempt, old_proficiency, new_proficiency


@validation_bp.route('/')
@login_required
def index():
    student = g.student
    assessments = SkillAssessment.query.all()
    validated_skills = ValidatedSkill.query.filter_by(student_id=student.id).all() if student else []
    attempts = AssessmentAttempt.query.filter_by(student_id=student.id).order_by(AssessmentAttempt.started_at.desc()).all() if student else []
    upgrades = SkillUpgradeHistory.query.filter_by(student_id=student.id).order_by(SkillUpgradeHistory.upgraded_at.desc()).all() if student else []

    return render_template(
        'validation/index.html',
        assessments=assessments,
        validated_skills=validated_skills,
        attempts=attempts,
        upgrades=upgrades
    )


@validation_bp.route('/take/<int:assessment_id>')
@login_required
def take_assessment(assessment_id):
    assessment = SkillAssessment.query.get_or_404(assessment_id)
    questions = AssessmentQuestion.query.filter_by(assessment_id=assessment.id).all()

    if assessment.assessment_type == 'python_code':
        q = questions[0] if questions else None
        examples = []
        if q and q.test_cases_json:
            try:
                examples = json.loads(q.test_cases_json)
            except Exception:
                examples = []
        return render_template('validation/coding_test.html', assessment=assessment, question=q, examples=examples)
    elif assessment.assessment_type == 'sql_query':
        return render_template('validation/sql_test.html', assessment=assessment, question=questions[0] if questions else None)

    return render_template('validation/take_assessment.html', assessment=assessment, questions=questions)


@validation_bp.route('/submit/<int:assessment_id>', methods=['POST'])
@login_required
def submit_assessment(assessment_id):
    student = g.student
    if not student:
        flash('Please use a student account to submit graded assessments.', 'warning')
        return redirect(url_for('validation.index'))

    assessment = SkillAssessment.query.get_or_404(assessment_id)
    questions = AssessmentQuestion.query.filter_by(assessment_id=assessment.id).all()

    total_marks = sum(q.marks for q in questions)
    earned_marks = 0
    results_detail = []
    answers_dict = {}

    for q in questions:
        field_name = f"question_{q.id}"
        student_ans = request.form.get(field_name, '').strip()
        answers_dict[str(q.id)] = student_ans

        eval_res = AssessmentEvaluator.evaluate_mcq(q, student_ans)
        if eval_res['is_correct']:
            earned_marks += eval_res['marks_awarded']

        results_detail.append({
            'question_id': q.id,
            'question_text': q.question_text,
            'student_answer': student_ans,
            'correct_option': q.correct_option,
            'is_correct': eval_res['is_correct'],
            'marks_awarded': eval_res['marks_awarded'],
            'explanation': q.explanation
        })

    score_pct = round((earned_marks / max(1, total_marks)) * 100.0, 1)
    passed = (score_pct >= assessment.passing_percentage)
    time_taken = int(request.form.get('time_taken', 120) or 120)

    attempt, old_proficiency, new_proficiency = _record_assessment_outcome(
        student=student,
        assessment=assessment,
        score_pct=score_pct,
        passed=passed,
        answers_payload=answers_dict,
        time_taken=time_taken,
        results_detail=results_detail
    )

    return render_template(
        'validation/results.html',
        assessment=assessment,
        attempt=attempt,
        score_pct=score_pct,
        passed=passed,
        earned_marks=earned_marks,
        total_marks=total_marks,
        results_detail=results_detail,
        old_proficiency=old_proficiency,
        new_proficiency=new_proficiency
    )


@validation_bp.route('/code-runner', methods=['POST'])
@login_required
def run_code():
    data = request.get_json() or {}
    code_str = data.get('code', '')
    assessment_id = data.get('assessment_id')
    submit_flag = bool(data.get('submit', False))

    assessment = db.session.get(SkillAssessment, int(assessment_id)) if assessment_id else None
    q = assessment.questions[0] if assessment and assessment.questions else None
    test_cases_json = q.test_cases_json if q else None

    eval_res = AssessmentEvaluator.evaluate_python_code(code_str, test_cases_json)

    if submit_flag and g.student and assessment:
        passed = eval_res['passed'] and (eval_res['score_percentage'] >= assessment.passing_percentage)
        attempt, old_p, new_p = _record_assessment_outcome(
            student=g.student,
            assessment=assessment,
            score_pct=eval_res['score_percentage'],
            passed=passed,
            answers_payload={'code': code_str},
            time_taken=int(data.get('time_taken', 180) or 180),
            results_detail=[{
                'question_id': q.id,
                'student_answer': code_str,
                'is_correct': passed,
                'marks_awarded': q.marks if passed else 0,
                'explanation': eval_res['output']
            }] if q else None
        )
        eval_res['submitted'] = True
        eval_res['passed'] = passed
        eval_res['attempt_id'] = attempt.id
        eval_res['old_proficiency'] = old_p
        eval_res['new_proficiency'] = new_p
        eval_res['new_readiness_score'] = round(g.student.career_readiness_score or 0, 1)
        if passed:
            eval_res['cert_id'] = CertificateService.generate_cert_id(attempt.id)
            eval_res['certificate_url'] = url_for('validation.view_certificate', attempt_id=attempt.id)

    return jsonify(eval_res)


@validation_bp.route('/sql-runner', methods=['POST'])
@login_required
def run_sql():
    data = request.get_json() or {}
    query_str = data.get('query', '')
    assessment_id = data.get('assessment_id')
    submit_flag = bool(data.get('submit', False))

    assessment = db.session.get(SkillAssessment, int(assessment_id)) if assessment_id else None
    q = assessment.questions[0] if assessment and assessment.questions else None
    test_cases_json = q.test_cases_json if q else None
    solution_code = q.solution_code if q else "SELECT name, salary FROM employees WHERE department = 'Engineering' AND salary > 80000 ORDER BY salary DESC;"

    eval_res = AssessmentEvaluator.evaluate_sql_query(query_str, test_cases_json, solution_code)

    if submit_flag and g.student and assessment:
        passed = eval_res['passed'] and (eval_res['score_percentage'] >= assessment.passing_percentage)
        attempt, old_p, new_p = _record_assessment_outcome(
            student=g.student,
            assessment=assessment,
            score_pct=eval_res['score_percentage'],
            passed=passed,
            answers_payload={'query': query_str},
            time_taken=int(data.get('time_taken', 150) or 150),
            results_detail=[{
                'question_id': q.id,
                'student_answer': query_str,
                'is_correct': passed,
                'marks_awarded': q.marks if passed else 0,
                'explanation': eval_res['output']
            }] if q else None
        )
        eval_res['submitted'] = True
        eval_res['passed'] = passed
        eval_res['attempt_id'] = attempt.id
        eval_res['old_proficiency'] = old_p
        eval_res['new_proficiency'] = new_p
        eval_res['new_readiness_score'] = round(g.student.career_readiness_score or 0, 1)
        if passed:
            eval_res['cert_id'] = CertificateService.generate_cert_id(attempt.id)
            eval_res['certificate_url'] = url_for('validation.view_certificate', attempt_id=attempt.id)

    return jsonify(eval_res)


@validation_bp.route('/history')
@login_required
def history():
    student = g.student
    attempts = AssessmentAttempt.query.filter_by(student_id=student.id).order_by(AssessmentAttempt.started_at.desc()).all() if student else []
    upgrades = SkillUpgradeHistory.query.filter_by(student_id=student.id).order_by(SkillUpgradeHistory.upgraded_at.desc()).all() if student else []
    return render_template('validation/history.html', attempts=attempts, upgrades=upgrades)


@validation_bp.route('/certificate/<int:attempt_id>')
@login_required
def view_certificate(attempt_id):
    attempt = AssessmentAttempt.query.get_or_404(attempt_id)
    if not attempt.passed:
        flash('Certificates are only issued for successfully passed assessments (score >= passing threshold).', 'warning')
        return redirect(url_for('validation.history'))

    host_url = request.host_url
    cert_data = CertificateService.get_certificate_data(attempt, host_url)
    return render_template('certificate.html', cert=cert_data, attempt=attempt)


@validation_bp.route('/verify')
def verify_lookup():
    lookup_id = request.args.get('cert_id', '').strip()
    if lookup_id:
        return redirect(url_for('validation.verify_certificate', cert_id=lookup_id))
    return render_template('validation/verify_public.html', valid=None, cert=None, cert_id='', attempt=None)


@validation_bp.route('/verify/<cert_id>')
def verify_certificate(cert_id):
    attempt_id = CertificateService.parse_cert_id(cert_id)
    attempt = db.session.get(AssessmentAttempt, attempt_id) if attempt_id else None

    if not attempt or not attempt.passed:
        return render_template('validation/verify_public.html', valid=False, cert=None, cert_id=cert_id, attempt=None), 404

    host_url = request.host_url
    cert_data = CertificateService.get_certificate_data(attempt, host_url)
    return render_template('validation/verify_public.html', valid=True, cert=cert_data, cert_id=cert_id, attempt=attempt)
