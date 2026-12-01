from flask import Blueprint, render_template, jsonify, g
from app.routes.auth import login_required
from app.models import (
    db, JobRole, Company, StudentSkill, ValidatedSkill,
    SkillAssessment, AssessmentAttempt, StudentRoadmap,
    RoadmapProgress, SkillUpgradeHistory, CompanyLink, RoleSkill
)
from app.ai.skill_matcher import SkillMatcher
from app.services.company_intelligence import CompanyIntelligenceService

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/')
@login_required
def index():
    student = g.student
    if not student:
        return render_template('dashboard/no_profile.html')

    # Load target role & company
    target_role = student.target_role or JobRole.query.first()
    target_company = student.target_company or Company.query.first()

    # Student skills
    student_skills = StudentSkill.query.filter_by(student_id=student.id).all()
    validated_skills = ValidatedSkill.query.filter_by(student_id=student.id).all()

    # Active roadmap
    roadmap = StudentRoadmap.query.filter_by(student_id=student.id, target_role_id=target_role.id).first()
    roadmap_items = []
    if roadmap:
        roadmap_items = RoadmapProgress.query.filter_by(roadmap_id=roadmap.id).all()

    # Assessment stats
    attempts = AssessmentAttempt.query.filter_by(student_id=student.id).all()
    passed_attempts = [a for a in attempts if a.passed]

    # Recent upgrades
    upgrades = SkillUpgradeHistory.query.filter_by(student_id=student.id).order_by(SkillUpgradeHistory.upgraded_at.desc()).limit(5).all()

    # Verified Links & Intelligence for Target Company
    verified_links = []
    target_company_intelligence = None
    if target_company:
        verified_links = CompanyLink.query.filter_by(company_id=target_company.id).all()
        target_company_intelligence = CompanyIntelligenceService.get_intelligence(target_company.slug, target_company.name)

    # Dynamic Match Calculation
    skills_map = {ss.skill.name: {
        'self_rating': ss.self_rating,
        'validated_rating': ss.validated_rating,
        'is_validated': ss.is_validated
    } for ss in student_skills}

    role_skills_list = []
    if target_role:
        for rs in target_role.role_skills:
            role_skills_list.append({
                'name': rs.skill.name,
                'importance': rs.importance,
                'required_proficiency': rs.required_proficiency,
                'weight': rs.weight
            })

    matcher = SkillMatcher()
    match_result = matcher.compute_match(
        candidate_text=f"{student.branch} {student.bio} {student.resume_extracted_text or ''}",
        student_skills_map=skills_map,
        role_title=target_role.title if target_role else "Software Developer",
        role_description=target_role.description if target_role else "",
        role_skills_list=role_skills_list
    )

    # Sync career readiness score
    student.career_readiness_score = match_result['match_score']
    db.session.commit()

    project_recommendation = CompanyIntelligenceService.recommend_for_student(
        company_slug=target_company.slug if target_company else 'infosys',
        company_name=target_company.name if target_company else 'Infosys',
        role_title=target_role.title if target_role else 'Backend Developer',
        missing_skills=match_result.get('missing_skills', []),
        partial_skills=match_result.get('partial_skills', [])
    )

    return render_template(
        'dashboard/index.html',
        student=student,
        target_role=target_role,
        target_company=target_company,
        student_skills=student_skills,
        validated_skills=validated_skills,
        roadmap=roadmap,
        roadmap_items=roadmap_items,
        attempts=attempts,
        passed_attempts=passed_attempts,
        upgrades=upgrades,
        verified_links=verified_links,
        target_company_intelligence=target_company_intelligence,
        project_recommendation=project_recommendation,
        match_result=match_result
    )

@dashboard_bp.route('/api/chart-data')
@login_required
def chart_data():
    student = g.student
    if not student:
        return jsonify({'error': 'No profile'}), 400

    target_role = student.target_role or JobRole.query.first()
    student_skills = StudentSkill.query.filter_by(student_id=student.id).all()
    skills_map = {ss.skill.name: ss for ss in student_skills}

    # 1. Radar Chart: Required vs Student Proficiency for Top 6 Skills of Target Role
    radar_labels = []
    radar_required = []
    radar_current = []

    if target_role:
        for rs in target_role.role_skills[:6]:
            s_name = rs.skill.name
            radar_labels.append(s_name)
            radar_required.append(rs.required_proficiency)
            
            st_sk = skills_map.get(s_name)
            if st_sk:
                cur_val = st_sk.validated_rating if st_sk.is_validated and st_sk.validated_rating > 0 else st_sk.self_rating
                radar_current.append(cur_val)
            else:
                radar_current.append(0)

    # 2. Bar Chart: Match Score Across All 10 Roles
    all_roles = JobRole.query.all()
    matcher = SkillMatcher()
    skills_input_map = {ss.skill.name: {
        'self_rating': ss.self_rating,
        'validated_rating': ss.validated_rating,
        'is_validated': ss.is_validated
    } for ss in student_skills}

    bar_labels = []
    bar_scores = []

    for r in all_roles:
        r_skills = [{
            'name': rs.skill.name,
            'importance': rs.importance,
            'required_proficiency': rs.required_proficiency,
            'weight': rs.weight
        } for rs in r.role_skills]

        m_res = matcher.compute_match(
            candidate_text=student.bio or "",
            student_skills_map=skills_input_map,
            role_title=r.title,
            role_description=r.description or "",
            role_skills_list=r_skills
        )
        bar_labels.append(r.title)
        bar_scores.append(m_res['match_score'])

    # 3. Doughnut Chart: Skill Status Distribution
    total_skills = len(student_skills)
    validated_count = sum(1 for s in student_skills if s.is_validated)
    unvalidated_count = total_skills - validated_count

    return jsonify({
        'radar': {
            'labels': radar_labels,
            'required': radar_required,
            'current': radar_current
        },
        'bar': {
            'labels': bar_labels,
            'scores': bar_scores
        },
        'doughnut': {
            'labels': ['Validated (Assessed)', 'Self-Rated / Resume', 'Missing Gaps'],
            'counts': [validated_count, unvalidated_count, max(0, 10 - total_skills)]
        }
    })
