import datetime
import csv
import io
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, Response, g
from app.routes.auth import admin_required
from app.models import (
    db, User, StudentProfile, Company, JobRole, Skill,
    CompanyLink, LearningResource, SkillAssessment, AssessmentQuestion,
    JobDescription, RoleResponsibility, RoleSkill
)
from app.services.link_verifier import LinkVerificationEngine

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/')
@admin_required
def index():
    students_count = StudentProfile.query.count()
    companies_count = Company.query.count()
    roles_count = JobRole.query.count()
    skills_count = Skill.query.count()
    links_count = CompanyLink.query.count()
    verified_links_count = CompanyLink.query.filter_by(status='VERIFIED').count()
    resources_count = LearningResource.query.count()
    questions_count = AssessmentQuestion.query.count()

    recent_students = StudentProfile.query.order_by(StudentProfile.created_at.desc()).limit(8).all()
    recent_links = CompanyLink.query.order_by(CompanyLink.last_checked_at.desc()).limit(8).all()

    # TPO Batch Readiness Distribution
    super_ready = StudentProfile.query.filter(StudentProfile.career_readiness_score >= 75).count()
    moderate_ready = StudentProfile.query.filter(StudentProfile.career_readiness_score >= 50, StudentProfile.career_readiness_score < 75).count()
    skill_deficit = StudentProfile.query.filter(StudentProfile.career_readiness_score < 50).count()

    total_candidates = max(1, students_count)
    super_ready_pct = round((super_ready / total_candidates) * 100, 1)
    moderate_ready_pct = round((moderate_ready / total_candidates) * 100, 1)
    skill_deficit_pct = round((skill_deficit / total_candidates) * 100, 1)

    # Real-Time DB Cohort Skill Deficit Aggregation across enrolled students & target roles
    all_students = StudentProfile.query.all()
    skill_gap_counts = {}
    for st in all_students:
        role = st.target_role or JobRole.query.first()
        if not role:
            continue
        st_skill_map = {
            ss.skill_id: (ss.validated_rating if ss.is_validated and ss.validated_rating > 0 else ss.self_rating)
            for ss in st.student_skills
        }
        for rs in role.role_skills:
            cur_lvl = st_skill_map.get(rs.skill_id, 0)
            if cur_lvl < rs.required_proficiency:
                s_name = rs.skill.name
                entry = skill_gap_counts.setdefault(s_name, {'count': 0, 'category': rs.skill.category})
                entry['count'] += 1

    skill_deficits = []
    sorted_gaps = sorted(skill_gap_counts.items(), key=lambda x: x[1]['count'], reverse=True)[:4]
    for s_name, info in sorted_gaps:
        pct = round((info['count'] / total_candidates) * 100)
        severity = 'danger' if pct >= 50 else ('warning' if pct >= 30 else 'info')
        status_msg = f"{info['count']} of {students_count} students below benchmark ({info['category']})"
        skill_deficits.append({
            'domain': s_name,
            'deficit_pct': pct,
            'status': status_msg,
            'severity': severity
        })

    if not skill_deficits:
        skill_deficits = [
            {'domain': 'Cohort Benchmark Healthy', 'deficit_pct': 0, 'status': 'All students currently meet core target skills', 'severity': 'success'}
        ]

    # Flagged / Broken / Needs-Review Links Queue
    flagged_links = CompanyLink.query.filter(CompanyLink.status.in_(['NEEDS REVIEW', 'EXPIRED'])).order_by(CompanyLink.last_checked_at.desc()).all()
    roles = JobRole.query.order_by(JobRole.title.asc()).all()

    return render_template(
        'admin/index.html',
        students_count=students_count,
        companies_count=companies_count,
        roles_count=roles_count,
        skills_count=skills_count,
        links_count=links_count,
        verified_links_count=verified_links_count,
        resources_count=resources_count,
        questions_count=questions_count,
        recent_students=recent_students,
        recent_links=recent_links,
        flagged_links=flagged_links,
        roles=roles,
        super_ready=super_ready,
        super_ready_pct=super_ready_pct,
        moderate_ready=moderate_ready,
        moderate_ready_pct=moderate_ready_pct,
        skill_deficit=skill_deficit,
        skill_deficit_pct=skill_deficit_pct,
        skill_deficits=skill_deficits
    )

@admin_bp.route('/export/eligible-students')
@admin_required
def export_eligible_students():
    min_cgpa = request.args.get('min_cgpa', type=float) or 0.0
    min_readiness = request.args.get('min_readiness', type=float) or 0.0
    role_id = request.args.get('role_id', type=int)

    query = StudentProfile.query
    if min_cgpa > 0:
        query = query.filter(StudentProfile.cgpa >= min_cgpa)
    if min_readiness > 0:
        query = query.filter(StudentProfile.career_readiness_score >= min_readiness)
    if role_id:
        query = query.filter(StudentProfile.target_role_id == role_id)

    students = query.order_by(StudentProfile.career_readiness_score.desc()).all()
    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        'Candidate ID', 'Full Name', 'Email', 'College', 'Branch',
        'Graduation Year', 'CGPA', 'Target Role', 'Target Company',
        'Career Readiness Score (%)', 'Validated Skills Count', 'GitHub Handle', 'Placement Eligibility'
    ])

    for s in students:
        val_count = len(s.validated_skills) if s.validated_skills else 0
        score = s.career_readiness_score or 0.0
        eligibility = 'Super-Ready (Tier-1 Shortlist)' if score >= 75 else ('Placement Eligible' if score >= 50 else 'Needs Remedial Upskilling')
        writer.writerow([
            f"STU-{s.id:04d}",
            s.user.full_name if s.user else "Candidate",
            s.user.email if s.user else "N/A",
            s.college,
            s.branch,
            s.graduation_year,
            s.cgpa,
            s.target_role.title if s.target_role else "Software Engineer",
            s.target_company.name if s.target_company else "General Tech Drive",
            f"{score:.1f}",
            val_count,
            s.github_username or 'Not Linked',
            eligibility
        ])

    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment;filename=SkillMatch_TPO_Eligible_Batch_2026.csv"}
    )

# ==================== COMPANY MANAGEMENT (CRUD) ====================

@admin_bp.route('/companies')
@admin_required
def companies():
    all_companies = Company.query.order_by(Company.name.asc()).all()
    return render_template('admin/companies.html', companies=all_companies)

@admin_bp.route('/companies/add', methods=['POST'])
@admin_required
def add_company():
    name = request.form.get('name', '').strip()
    industry = request.form.get('industry', 'Information Technology').strip()
    headquarters = request.form.get('headquarters', 'Bengaluru, India').strip()
    size = request.form.get('size', '5,000+ employees').strip()
    description = request.form.get('description', '').strip()
    rating = float(request.form.get('rating', 4.2))
    hiring_status = request.form.get('hiring_status', 'Actively Hiring Campus Batch 2026').strip()
    website_url = request.form.get('website_url', '').strip()
    career_url = request.form.get('career_url', '').strip()

    if not name:
        flash('Company name is required.', 'danger')
        return redirect(url_for('admin.companies'))

    slug = name.lower().replace(' ', '-').replace('&', 'and').replace('.', '')
    existing = Company.query.filter_by(slug=slug).first()
    if existing:
        flash(f"Company '{name}' already exists in the system.", 'warning')
        return redirect(url_for('admin.companies'))

    now = datetime.datetime.utcnow()
    comp = Company(
        name=name,
        slug=slug,
        industry=industry,
        headquarters=headquarters,
        size=size,
        description=description or f"Leading technology organization hiring for CSE graduate roles.",
        rating=rating,
        hiring_status=hiring_status,
        verified_status='VERIFIED',
        created_at=now
    )
    db.session.add(comp)
    db.session.flush()

    # Add default links if provided
    if website_url:
        w_res = LinkVerificationEngine.verify_link(website_url, comp.slug, 'website')
        cl_web = CompanyLink(
            company_id=comp.id,
            link_type='website',
            url=website_url,
            title=f"{comp.name} Corporate Portal",
            status=w_res['status'],
            http_status=w_res['http_status'],
            notes=w_res['notes'],
            last_checked_at=now
        )
        db.session.add(cl_web)

    if career_url:
        c_res = LinkVerificationEngine.verify_link(career_url, comp.slug, 'career_portal')
        cl_car = CompanyLink(
            company_id=comp.id,
            link_type='career_portal',
            url=career_url,
            title=f"{comp.name} Official Careers Gateway",
            status=c_res['status'],
            http_status=c_res['http_status'],
            notes=c_res['notes'],
            last_checked_at=now
        )
        db.session.add(cl_car)

    # Standard interview notice link
    cl_int = CompanyLink(
        company_id=comp.id,
        link_type='interview_process',
        url='#unavailable',
        title="Official Interview Protocol",
        status='UNAVAILABLE',
        http_status=0,
        notes=LinkVerificationEngine.UNAVAILABLE_INTERVIEW_NOTICE,
        last_checked_at=now
    )
    db.session.add(cl_int)

    db.session.commit()
    flash(f"Company '{name}' added successfully with verified career links!", 'success')
    return redirect(url_for('admin.companies'))

@admin_bp.route('/companies/<int:company_id>/edit', methods=['POST'])
@admin_required
def edit_company(company_id):
    comp = Company.query.get_or_404(company_id)
    comp.name = request.form.get('name', comp.name).strip()
    comp.industry = request.form.get('industry', comp.industry).strip()
    comp.headquarters = request.form.get('headquarters', comp.headquarters).strip()
    comp.size = request.form.get('size', comp.size).strip()
    comp.hiring_status = request.form.get('hiring_status', comp.hiring_status).strip()
    comp.rating = float(request.form.get('rating', comp.rating))
    comp.description = request.form.get('description', comp.description).strip()

    db.session.commit()
    flash(f"Company '{comp.name}' updated successfully.", 'success')
    return redirect(url_for('admin.companies'))

@admin_bp.route('/companies/<int:company_id>/delete', methods=['POST'])
@admin_required
def delete_company(company_id):
    comp = Company.query.get_or_404(company_id)
    name = comp.name
    db.session.delete(comp)
    db.session.commit()
    flash(f"Company '{name}' and its associated links were removed.", 'info')
    return redirect(url_for('admin.companies'))

@admin_bp.route('/companies/<int:company_id>/links/add', methods=['POST'])
@admin_required
def add_company_link(company_id):
    comp = Company.query.get_or_404(company_id)
    link_type = request.form.get('link_type', 'website').strip()
    title = request.form.get('title', '').strip()
    url = request.form.get('url', '').strip()

    if not title or not url:
        flash('Link title and URL are required.', 'danger')
        return redirect(url_for('companies.detail', company_id=comp.id))

    res = LinkVerificationEngine.verify_link(url, comp.slug, link_type)
    cl = CompanyLink(
        company_id=comp.id,
        link_type=link_type,
        url=url,
        title=title,
        status=res['status'],
        http_status=res['http_status'],
        notes=res['notes'],
        last_checked_at=datetime.datetime.utcnow()
    )
    db.session.add(cl)
    db.session.commit()

    flash(f"New link '{title}' added to {comp.name} with verification status '{res['status']}'!", 'success')
    return redirect(url_for('companies.detail', company_id=comp.id))

# ==================== LINK VERIFICATION AUDITING ====================

@admin_bp.route('/links')
@admin_required
def links():
    status_filter = request.args.get('status', '').strip()
    company_filter = request.args.get('company_id', type=int)

    links_query = CompanyLink.query

    if status_filter:
        links_query = links_query.filter_by(status=status_filter)
    if company_filter:
        links_query = links_query.filter_by(company_id=company_filter)

    all_links = links_query.order_by(CompanyLink.company_id.asc()).all()
    companies = Company.query.all()

    return render_template(
        'admin/links.html',
        links=all_links,
        companies=companies,
        status_filter=status_filter,
        company_filter=company_filter
    )

@admin_bp.route('/links/verify-all', methods=['POST'])
@admin_required
def verify_all_links():
    all_links = CompanyLink.query.all()
    verified_count = 0

    for link in all_links:
        comp_slug = link.company.slug if link.company else None
        res = LinkVerificationEngine.verify_link(link.url, comp_slug, link.link_type)
        link.status = res['status']
        link.http_status = res['http_status']
        link.last_checked_at = res['verified_date']
        link.notes = res['notes']
        if res['status'] == 'VERIFIED':
            verified_count += 1

    db.session.commit()
    flash(f"Link verification complete. Checked {len(all_links)} company recruitment links. {verified_count} links confirmed VERIFIED.", 'success')
    return redirect(url_for('admin.links'))

@admin_bp.route('/links/<int:link_id>/edit', methods=['POST'])
@admin_required
def edit_link(link_id):
    link = CompanyLink.query.get_or_404(link_id)
    url = request.form.get('url', '').strip()
    status = request.form.get('status', 'VERIFIED').strip()
    notes = request.form.get('notes', '').strip()

    if url:
        link.url = url
    link.status = status
    link.notes = notes
    link.last_checked_at = datetime.datetime.utcnow()
    db.session.commit()

    flash('Link updated successfully.', 'success')
    return redirect(url_for('admin.links'))

@admin_bp.route('/links/<int:link_id>/delete', methods=['POST'])
@admin_required
def delete_link(link_id):
    link = CompanyLink.query.get_or_404(link_id)
    db.session.delete(link)
    db.session.commit()
    flash('Link removed.', 'info')
    return redirect(url_for('admin.links'))

# ==================== LEARNING RESOURCES (COURSES) CRUD ====================

@admin_bp.route('/resources')
@admin_required
def resources():
    all_resources = LearningResource.query.order_by(LearningResource.skill_id.asc()).all()
    skills = Skill.query.order_by(Skill.name.asc()).all()
    return render_template('admin/resources.html', resources=all_resources, skills=skills)

@admin_bp.route('/resources/add', methods=['POST'])
@admin_required
def add_resource():
    skill_id = request.form.get('skill_id', type=int)
    title = request.form.get('title', '').strip()
    provider = request.form.get('provider', '').strip()
    resource_type = request.form.get('resource_type', 'tutorial').strip()
    url = request.form.get('url', '').strip()
    difficulty = request.form.get('difficulty', 'Intermediate').strip()
    estimated_hours = float(request.form.get('estimated_hours', 5.0))

    if not skill_id or not title or not url:
        flash('Skill, Title, and URL are required.', 'danger')
        return redirect(url_for('admin.resources'))

    res = LearningResource(
        skill_id=skill_id,
        title=title,
        provider=provider or 'Official Documentation',
        resource_type=resource_type,
        url=url,
        difficulty=difficulty,
        estimated_hours=estimated_hours,
        is_free=True,
        is_verified=True,
        rating=4.9
    )
    db.session.add(res)
    db.session.commit()

    flash(f"Learning resource / course '{title}' added successfully!", 'success')
    return redirect(url_for('admin.resources'))

@admin_bp.route('/resources/<int:resource_id>/edit', methods=['POST'])
@admin_required
def edit_resource(resource_id):
    res = LearningResource.query.get_or_404(resource_id)
    res.title = request.form.get('title', res.title).strip()
    res.provider = request.form.get('provider', res.provider).strip()
    res.url = request.form.get('url', res.url).strip()
    res.resource_type = request.form.get('resource_type', res.resource_type).strip()
    res.difficulty = request.form.get('difficulty', res.difficulty).strip()
    res.estimated_hours = float(request.form.get('estimated_hours', res.estimated_hours))

    db.session.commit()
    flash(f"Resource '{res.title}' updated.", 'success')
    return redirect(url_for('admin.resources'))

@admin_bp.route('/resources/<int:resource_id>/delete', methods=['POST'])
@admin_required
def delete_resource(resource_id):
    res = LearningResource.query.get_or_404(resource_id)
    title = res.title
    db.session.delete(res)
    db.session.commit()
    flash(f"Resource '{title}' deleted.", 'info')
    return redirect(url_for('admin.resources'))

# ==================== SKILLS & ROLES CRUD ====================

@admin_bp.route('/skills')
@admin_required
def skills():
    all_skills = Skill.query.order_by(Skill.category.asc(), Skill.name.asc()).all()
    return render_template('admin/skills.html', skills=all_skills)

@admin_bp.route('/skills/add', methods=['POST'])
@admin_required
def add_skill():
    name = request.form.get('name', '').strip()
    category = request.form.get('category', 'Languages').strip()
    description = request.form.get('description', '').strip()
    diff = request.form.get('difficulty_level', 'Intermediate').strip()
    icon = request.form.get('icon', 'bi-code-slash').strip()

    if not name:
        flash('Skill name is required.', 'danger')
        return redirect(url_for('admin.skills'))

    slug = name.lower().replace(' ', '-').replace('&', 'and')
    existing = Skill.query.filter_by(slug=slug).first()
    if existing:
        flash(f"Skill '{name}' already exists.", 'warning')
        return redirect(url_for('admin.skills'))

    sk = Skill(name=name, slug=slug, category=category, description=description, difficulty_level=diff, icon=icon)
    db.session.add(sk)
    db.session.commit()
    flash(f"Skill '{name}' added to {category}!", 'success')
    return redirect(url_for('admin.skills'))

@admin_bp.route('/skills/<int:skill_id>/delete', methods=['POST'])
@admin_required
def delete_skill(skill_id):
    sk = Skill.query.get_or_404(skill_id)
    name = sk.name
    db.session.delete(sk)
    db.session.commit()
    flash(f"Skill '{name}' deleted.", 'info')
    return redirect(url_for('admin.skills'))

@admin_bp.route('/roles')
@admin_required
def roles():
    all_roles = JobRole.query.all()
    skills = Skill.query.order_by(Skill.name.asc()).all()
    return render_template('admin/roles.html', roles=all_roles, skills=skills)

@admin_bp.route('/roles/add', methods=['POST'])
@admin_required
def add_role():
    title = request.form.get('title', '').strip()
    department = request.form.get('department', 'Engineering').strip()
    exp_level = request.form.get('experience_level', 'Entry Level / 0-2 yrs').strip()
    salary = request.form.get('avg_salary_lpa', '7.0 - 18.0 LPA').strip()
    description = request.form.get('description', '').strip()

    if not title:
        flash('Role title is required.', 'danger')
        return redirect(url_for('admin.roles'))

    slug = title.lower().replace(' ', '-').replace('/', '-')
    existing = JobRole.query.filter_by(slug=slug).first()
    if existing:
        flash(f"Role '{title}' already exists.", 'warning')
        return redirect(url_for('admin.roles'))

    jr = JobRole(title=title, slug=slug, department=department, experience_level=exp_level, avg_salary_lpa=salary, description=description)
    db.session.add(jr)
    db.session.commit()
    flash(f"Career role '{title}' created!", 'success')
    return redirect(url_for('admin.roles'))

@admin_bp.route('/roles/<int:role_id>/delete', methods=['POST'])
@admin_required
def delete_role(role_id):
    jr = JobRole.query.get_or_404(role_id)
    title = jr.title
    db.session.delete(jr)
    db.session.commit()
    flash(f"Role '{title}' removed.", 'info')
    return redirect(url_for('admin.roles'))

# ==================== QUESTIONS CRUD ====================

@admin_bp.route('/questions')
@admin_required
def questions():
    assessments = SkillAssessment.query.all()
    all_questions = AssessmentQuestion.query.all()
    return render_template('admin/questions.html', questions=all_questions, assessments=assessments)

@admin_bp.route('/questions/add', methods=['POST'])
@admin_required
def add_question():
    assessment_id = request.form.get('assessment_id', type=int)
    question_text = request.form.get('question_text', '').strip()
    q_type = request.form.get('question_type', 'mcq').strip()
    op_a = request.form.get('option_a', '').strip()
    op_b = request.form.get('option_b', '').strip()
    op_c = request.form.get('option_c', '').strip()
    op_d = request.form.get('option_d', '').strip()
    corr = request.form.get('correct_option', 'A').strip().upper()
    expl = request.form.get('explanation', '').strip()
    marks = int(request.form.get('marks', 1))

    if not assessment_id or not question_text:
        flash('Assessment and Question prompt are required.', 'danger')
        return redirect(url_for('admin.questions'))

    q = AssessmentQuestion(
        assessment_id=assessment_id,
        question_text=question_text,
        question_type=q_type,
        option_a=op_a,
        option_b=op_b,
        option_c=op_c,
        option_d=op_d,
        correct_option=corr,
        explanation=expl,
        marks=marks
    )
    db.session.add(q)
    db.session.commit()
    flash('Question added to assessment bank!', 'success')
    return redirect(url_for('admin.questions'))

@admin_bp.route('/questions/<int:question_id>/delete', methods=['POST'])
@admin_required
def delete_question(question_id):
    q = AssessmentQuestion.query.get_or_404(question_id)
    db.session.delete(q)
    db.session.commit()
    flash('Question removed from assessment.', 'info')
    return redirect(url_for('admin.questions'))
