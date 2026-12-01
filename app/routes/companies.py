from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for, g
from app.routes.auth import login_required
from app.models import db, Company, CompanyLink, JobRole, JobDescription, StudentSkill
from app.services.link_verifier import LinkVerificationEngine
from app.services.company_intelligence import CompanyIntelligenceService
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

@companies_bp.route('/projects')
def projects():
    all_projects = CompanyIntelligenceService.get_all_projects()

    # Query Filters
    selected_company = request.args.get('company', '').strip().lower()
    selected_domain = request.args.get('domain', '').strip().lower()
    search_query = request.args.get('q', '').strip().lower()

    filtered_projects = []
    domains_set = set()
    companies_set = set()

    for p in all_projects:
        domains_set.add(p.get('target_domain', 'General Systems'))
        companies_set.add(p.get('company_name', 'Tech Employer'))

        # Company filter
        if selected_company:
            p_slug = p.get('company_slug', '').lower()
            p_name = p.get('company_name', '').lower()
            if selected_company not in p_slug and selected_company not in p_name:
                continue

        # Domain filter
        if selected_domain:
            if selected_domain not in p.get('target_domain', '').lower():
                continue

        # Text search
        if search_query:
            text_corpus = f"{p.get('title', '')} {p.get('target_domain', '')} {p.get('tech_stack', '')} {p.get('recruiter_appeal', '')}".lower()
            if search_query not in text_corpus:
                continue

        filtered_projects.append(p)

    db_companies = Company.query.all()
    company_id_map = {c.slug.lower(): c.id for c in db_companies}
    for p in filtered_projects:
        slug_key = p.get('company_slug', '').lower()
        cid = company_id_map.get(slug_key)
        if not cid:
            for c_slug, c_id in company_id_map.items():
                if slug_key in c_slug or c_slug in slug_key:
                    cid = c_id
                    break
        p['company_id'] = cid

    return render_template(
        'companies/projects.html',
        projects=filtered_projects,
        all_projects_count=len(all_projects),
        domains=sorted(list(domains_set)),
        companies=sorted(list(companies_set)),
        selected_company=selected_company,
        selected_domain=selected_domain,
        search_query=search_query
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

    intelligence = CompanyIntelligenceService.get_intelligence(company.slug, company.name)

    return render_template(
        'companies/detail.html',
        company=company,
        links=links,
        links_by_type=links_by_type,
        job_descriptions=job_descriptions,
        intelligence=intelligence,
        interview_notice=LinkVerificationEngine.UNAVAILABLE_INTERVIEW_NOTICE
    )

@companies_bp.route('/links/<int:link_id>/report', methods=['POST'])
@login_required
def report_link(link_id):
    link = CompanyLink.query.get_or_404(link_id)
    issue_type = request.form.get('issue_type', 'Broken / Inaccessible')
    link.notes = f"Flagged by student as {issue_type}. Pending TPO re-verification."
    link.status = "NEEDS REVIEW"
    db.session.commit()
    flash(f"Portal '{link.title}' has been flagged for TPO review. Thank you for contributing to placement data integrity!", "info")
    return redirect(url_for('companies.detail', company_id=link.company_id))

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
