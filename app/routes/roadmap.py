import datetime
from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash, g
from app.routes.auth import login_required
from app.models import (
    db, JobRole, Skill, StudentSkill, StudentRoadmap,
    RoadmapProgress, LearningResource, SkillAssessment
)

roadmap_bp = Blueprint('roadmap', __name__)

@roadmap_bp.route('/')
@login_required
def index():
    student = g.student
    target_role = student.target_role or JobRole.query.first()

    # Fetch or generate roadmap
    roadmap = StudentRoadmap.query.filter_by(student_id=student.id, target_role_id=target_role.id).first()
    if not roadmap:
        roadmap = StudentRoadmap(
            student_id=student.id,
            target_role_id=target_role.id,
            status='active',
            overall_progress_percentage=0.0
        )
        db.session.add(roadmap)
        db.session.flush()

        # Seed progress items from target role skills
        for rs in target_role.role_skills:
            st_sk = StudentSkill.query.filter_by(student_id=student.id, skill_id=rs.skill_id).first()
            cur_p = st_sk.validated_rating if st_sk and st_sk.is_validated else (st_sk.self_rating if st_sk else 0)
            status_val = 'completed' if cur_p >= rs.required_proficiency else ('in_progress' if cur_p > 0 else 'not_started')

            rp = RoadmapProgress(
                roadmap_id=roadmap.id,
                skill_id=rs.skill_id,
                status=status_val,
                target_proficiency=rs.required_proficiency,
                current_proficiency=cur_p
            )
            db.session.add(rp)
        db.session.commit()

    # Load progress items alongside resources and assessments
    items = RoadmapProgress.query.filter_by(roadmap_id=roadmap.id).all()

    roadmap_data = []
    total_items = len(items)
    completed_items = 0

    for idx, item in enumerate(items, start=1):
        if item.status == 'completed':
            completed_items += 1

        resources = LearningResource.query.filter_by(skill_id=item.skill_id).all()
        assessments = SkillAssessment.query.filter_by(skill_id=item.skill_id).all()

        # Practical project suggestion generator based on skill
        project_suggestion = f"Build a mini-application using {item.skill.name} integrating unit tests and deployment."
        if 'SQL' in item.skill.name:
            project_suggestion = "Design a 3NF normalized schema for an E-Commerce system with complex aggregated reports."
        elif 'Python' in item.skill.name:
            project_suggestion = "Develop an automated CLI web scraper or RESTful microservice with error handling."
        elif 'React' in item.skill.name:
            project_suggestion = "Construct an interactive dashboard with search filters, modals, and responsive layout."

        roadmap_data.append({
            'sequence_num': idx,
            'progress_id': item.id,
            'skill': item.skill,
            'target_proficiency': item.target_proficiency,
            'current_proficiency': item.current_proficiency,
            'status': item.status,
            'resources': resources,
            'assessments': assessments,
            'project_suggestion': project_suggestion,
            'est_hours': sum(r.estimated_hours for r in resources) or 8.0
        })

    # Recalculate roadmap completion percentage
    roadmap_pct = round((completed_items / max(1, total_items)) * 100, 1)
    roadmap.overall_progress_percentage = roadmap_pct
    db.session.commit()

    return render_template(
        'roadmap/index.html',
        student=student,
        target_role=target_role,
        roadmap=roadmap,
        roadmap_data=roadmap_data,
        completed_items=completed_items,
        total_items=total_items
    )

@roadmap_bp.route('/progress/update', methods=['POST'])
@login_required
def update_progress():
    data = request.get_json() or {}
    progress_id = data.get('progress_id')
    new_status = data.get('status')

    if not progress_id or new_status not in ('not_started', 'in_progress', 'completed'):
        return jsonify({'error': 'Invalid request parameters'}), 400

    rp = RoadmapProgress.query.get_or_404(progress_id)
    rp.status = new_status
    if new_status == 'completed':
        rp.completed_at = datetime.datetime.utcnow()
    elif new_status == 'in_progress':
        rp.started_at = datetime.datetime.utcnow()

    # Recalculate roadmap %
    roadmap = rp.roadmap
    all_items = RoadmapProgress.query.filter_by(roadmap_id=roadmap.id).all()
    completed_cnt = sum(1 for i in all_items if i.status == 'completed')
    roadmap.overall_progress_percentage = round((completed_cnt / max(1, len(all_items))) * 100, 1)

    db.session.commit()

    return jsonify({
        'success': True,
        'new_status': rp.status,
        'roadmap_percentage': roadmap.overall_progress_percentage,
        'notice': 'Learning progress updated. To upgrade your verified skill proficiency level, complete the official assessment challenge.'
    })
