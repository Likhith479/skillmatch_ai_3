from flask import Blueprint, render_template, request, jsonify, g
from app.routes.auth import login_required
from app.models import (
    db, JobRole, StudentSkill, CareerPathComparison,
    CareerPathResult, Skill
)
from app.ai.skill_matcher import SkillMatcher
from app.ai.simulator import CareerReadinessSimulator

compare_bp = Blueprint('career_compare', __name__)

@compare_bp.route('/compare', methods=['GET', 'POST'])
@login_required
def compare():
    student = g.student
    all_roles = JobRole.query.all()

    # Default 3 roles
    role1_id = request.values.get('role1_id', type=int) or (all_roles[0].id if len(all_roles) > 0 else 1)
    role2_id = request.values.get('role2_id', type=int) or (all_roles[1].id if len(all_roles) > 1 else 2)
    role3_id = request.values.get('role3_id', type=int) or (all_roles[5].id if len(all_roles) > 5 else 3)

    r1 = db.session.get(JobRole, role1_id)
    r2 = db.session.get(JobRole, role2_id)
    r3 = db.session.get(JobRole, role3_id)

    selected_roles = [r1, r2, r3]

    # Load student skills
    student_skills = StudentSkill.query.filter_by(student_id=student.id).all() if student else []
    skills_map = {ss.skill.name: {
        'self_rating': ss.self_rating,
        'validated_rating': ss.validated_rating,
        'is_validated': ss.is_validated
    } for ss in student_skills}

    matcher = SkillMatcher()
    comparisons_data = []

    for role in selected_roles:
        if not role:
            continue
        role_skills_list = [{
            'name': rs.skill.name,
            'importance': rs.importance,
            'required_proficiency': rs.required_proficiency,
            'weight': rs.weight
        } for rs in role.role_skills]

        res = matcher.compute_match(
            candidate_text=f"{student.bio or ''} {student.resume_extracted_text or ''}" if student else "",
            student_skills_map=skills_map,
            role_title=role.title,
            role_description=role.description or "",
            role_skills_list=role_skills_list
        )

        est_hours = sum(m.get('gap', 1) * 12.0 for m in res['missing_skills']) + sum(p.get('gap', 1) * 8.0 for p in res['partial_skills'])

        comparisons_data.append({
            'role': role,
            'match_score': res['match_score'],
            'skill_coverage': res['skill_coverage_percentage'],
            'proficiency_alignment': res['proficiency_alignment'],
            'matched_skills': res['matched_skills'],
            'partial_skills': res['partial_skills'],
            'missing_skills': res['missing_skills'],
            'missing_count': res['missing_count'],
            'estimated_learning_hours': round(est_hours, 1),
            'explanation': res['explanation']
        })

    # Find highest recommended path
    best_path = max(comparisons_data, key=lambda x: x['match_score']) if comparisons_data else None

    return render_template(
        'career_compare/index.html',
        all_roles=all_roles,
        role1_id=role1_id,
        role2_id=role2_id,
        role3_id=role3_id,
        comparisons_data=comparisons_data,
        best_path=best_path
    )

@compare_bp.route('/simulator')
@login_required
def simulator():
    student = g.student
    target_role = student.target_role or JobRole.query.first()
    all_roles = JobRole.query.all()
    all_skills = Skill.query.all()

    student_skills = StudentSkill.query.filter_by(student_id=student.id).all() if student else []
    student_skill_ids = {ss.skill_id for ss in student_skills}

    # Potential skills to simulate learning (skills not yet mastered)
    potential_skills = [s for s in all_skills]

    return render_template(
        'career_compare/simulator.html',
        student=student,
        target_role=target_role,
        all_roles=all_roles,
        potential_skills=potential_skills
    )

@compare_bp.route('/simulator/run', methods=['POST'])
@login_required
def run_simulation():
    student = g.student
    data = request.get_json() or {}

    role_id = data.get('role_id')
    selected_role = db.session.get(JobRole, role_id) if role_id else (student.target_role or JobRole.query.first())
    simulated_skills = data.get('simulated_skills', {}) # {skill_name: target_level}

    if not simulated_skills:
        return jsonify({'error': 'Please select at least one skill to simulate.'}), 400

    student_skills = StudentSkill.query.filter_by(student_id=student.id).all() if student else []
    skills_map = {ss.skill.name: {
        'self_rating': ss.self_rating,
        'validated_rating': ss.validated_rating,
        'is_validated': ss.is_validated
    } for ss in student_skills}

    role_skills_list = [{
        'name': rs.skill.name,
        'importance': rs.importance,
        'required_proficiency': rs.required_proficiency,
        'weight': rs.weight
    } for rs in selected_role.role_skills]

    sim = CareerReadinessSimulator()
    sim_result = sim.simulate_upgrade(
        current_candidate_text=f"{student.bio or ''} {student.resume_extracted_text or ''}" if student else "",
        current_skills_map=skills_map,
        role_title=selected_role.title,
        role_description=selected_role.description or "",
        role_skills_list=role_skills_list,
        simulated_upgrades=simulated_skills
    )

    return jsonify(sim_result)
