from flask import Blueprint, render_template, request, g
from app.routes.auth import login_required
from app.models import db, JobRole, StudentSkill
from app.ai.skill_matcher import SkillMatcher
from app.ai.gap_analyzer import SkillGapAnalyzer
from app.services.company_intelligence import CompanyIntelligenceService

gap_bp = Blueprint('gap_analysis', __name__)

@gap_bp.route('/')
@login_required
def index():
    student = g.student
    target_role_id = request.args.get('role_id', type=int)

    all_roles = JobRole.query.all()
    selected_role = None

    if target_role_id:
        selected_role = db.session.get(JobRole, target_role_id)
    if not selected_role and student and student.target_role:
        selected_role = student.target_role
    if not selected_role:
        selected_role = all_roles[0] if all_roles else None

    # Load student skills
    student_skills = StudentSkill.query.filter_by(student_id=student.id).all() if student else []
    skills_map = {ss.skill.name: {
        'self_rating': ss.self_rating,
        'validated_rating': ss.validated_rating,
        'is_validated': ss.is_validated
    } for ss in student_skills}

    role_skills_list = []
    if selected_role:
        for rs in selected_role.role_skills:
            role_skills_list.append({
                'name': rs.skill.name,
                'importance': rs.importance,
                'required_proficiency': rs.required_proficiency,
                'weight': rs.weight
            })

    matcher = SkillMatcher()
    match_result = matcher.compute_match(
        candidate_text=f"{student.bio or ''} {student.resume_extracted_text or ''}" if student else "",
        student_skills_map=skills_map,
        role_title=selected_role.title if selected_role else "",
        role_description=selected_role.description if selected_role else "",
        role_skills_list=role_skills_list
    )

    # Detailed Prioritized Gaps
    gap_items = SkillGapAnalyzer.analyze_gaps(match_result)

    high_priority_gaps = [g for g in gap_items if g['priority'] == 'High']
    medium_priority_gaps = [g for g in gap_items if g['priority'] == 'Medium']
    low_priority_gaps = [g for g in gap_items if g['priority'] == 'Low']

    total_est_hours = sum(g['estimated_hours'] for g in gap_items)

    target_comp = student.target_company if student else None
    project_recommendation = CompanyIntelligenceService.recommend_for_student(
        company_slug=target_comp.slug if target_comp else 'flipkart',
        company_name=target_comp.name if target_comp else 'Top Tech Employers',
        role_title=selected_role.title if selected_role else 'Backend Developer',
        missing_skills=match_result.get('missing_skills', []),
        partial_skills=match_result.get('partial_skills', [])
    )

    return render_template(
        'gap_analysis/index.html',
        all_roles=all_roles,
        selected_role=selected_role,
        target_company=target_comp,
        match_result=match_result,
        gap_items=gap_items,
        high_priority_gaps=high_priority_gaps,
        medium_priority_gaps=medium_priority_gaps,
        low_priority_gaps=low_priority_gaps,
        project_recommendation=project_recommendation,
        total_est_hours=round(total_est_hours, 1)
    )
