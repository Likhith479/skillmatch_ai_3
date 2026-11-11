from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for, g
from app.routes.auth import login_required
from app.models import db, Company, CompanyLink, JobRole, JobDescription, StudentSkill
from app.services.link_verifier import LinkVerificationEngine
from app.ai.skill_matcher import SkillMatcher

companies_bp = Blueprint('companies', __name__)

@companies_bp.route('/')
def index():
    query = request.args.get('q', '').strip()
    industry_filter = request.args.get('industry', '').strip()

    companies_query = Company.query

    if query:
        companies_query = companies_query.filter(Company.name.ilike(f"%{query}%"))
    if industry_filter:
        companies_query = companies_query.filter(Company.industry == industry_filter)

    companies = companies_query.all()
    industries = db.session.query(Company.industry).distinct().all()
    industries = [i[0] for i in industries if i[0]]

    return render_template(
        'companies/index.html',
        companies=companies,
        industries=industries,
        query=query,
        industry_filter=industry_filter
    )

@companies_bp.route('/<int:company_id>')
def detail(company_id):
    company = Company.query.get_or_404(company_id)
    links = CompanyLink.query.filter_by(company_id=company.id).all()
    job_descriptions = JobDescription.query.filter_by(company_id=company.id).all()

    # Organize links by type
    links_by_type = {}
    for l in links:
        links_by_type[l.link_type] = l

    return render_template(
        'companies/detail.html',
        company=company,
        links=links,
        links_by_type=links_by_type,
        job_descriptions=job_descriptions,
        interview_notice=LinkVerificationEngine.UNAVAILABLE_INTERVIEW_NOTICE
    )

@companies_bp.route('/links/<int:link_id>/verify', methods=['POST'])
@login_required
def verify_link_ajax(link_id):
    link = CompanyLink.query.get_or_404(link_id)
    result = LinkVerificationEngine.verify_link(
        url=link.url,
        company_slug=link.company.slug,
        link_type=link.link_type
    )

    link.status = result['status']
    link.http_status = result['http_status']
    link.last_checked_at = result['verified_date']
    link.notes = result['notes']
    db.session.commit()

    return jsonify({
        'status': link.status,
        'http_status': link.http_status,
        'verified_at': link.last_checked_at.strftime('%b %d, %Y %H:%M UTC'),
        'notes': link.notes
    })

@companies_bp.route('/roles')
def roles():
    all_roles = JobRole.query.all()
    student = g.student

    role_matches = {}
    if student:
        student_skills = StudentSkill.query.filter_by(student_id=student.id).all()
        skills_map = {ss.skill.name: {
            'self_rating': ss.self_rating,
            'validated_rating': ss.validated_rating,
            'is_validated': ss.is_validated
        } for ss in student_skills}

        matcher = SkillMatcher()
        for r in all_roles:
            r_skills = [{
                'name': rs.skill.name,
                'importance': rs.importance,
                'required_proficiency': rs.required_proficiency,
                'weight': rs.weight
            } for rs in r.role_skills]

            res = matcher.compute_match(
                candidate_text=student.bio or "",
                student_skills_map=skills_map,
                role_title=r.title,
                role_description=r.description or "",
                role_skills_list=r_skills
            )
            role_matches[r.id] = res['match_score']

    return render_template('companies/roles.html', roles=all_roles, role_matches=role_matches)

@companies_bp.route('/roles/<int:role_id>')
def role_detail(role_id):
    role = JobRole.query.get_or_404(role_id)
    student = g.student

    match_result = None
    if student:
        student_skills = StudentSkill.query.filter_by(student_id=student.id).all()
        skills_map = {ss.skill.name: {
            'self_rating': ss.self_rating,
            'validated_rating': ss.validated_rating,
            'is_validated': ss.is_validated
        } for ss in student_skills}

        r_skills = [{
            'name': rs.skill.name,
            'importance': rs.importance,
            'required_proficiency': rs.required_proficiency,
            'weight': rs.weight
        } for rs in role.role_skills]

        matcher = SkillMatcher()
        match_result = matcher.compute_match(
            candidate_text=f"{student.bio or ''} {student.resume_extracted_text or ''}",
            student_skills_map=skills_map,
            role_title=role.title,
            role_description=role.description or "",
            role_skills_list=r_skills
        )

    return render_template('companies/role_detail.html', role=role, match_result=match_result)
