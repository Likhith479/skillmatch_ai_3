import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, g
from app.routes.auth import login_required
from app.models import db, Company, JobRole, JobDescription, JobRequirementSkill, Skill, StudentSkill
from app.ai.resume_parser import ResumeParser

tracker_bp = Blueprint('tracker', __name__)

@tracker_bp.route('/')
@login_required
def index():
    student = g.student
    jds = JobDescription.query.order_by(JobDescription.verified_date.desc()).all()

    # Calculate student compliance for each JD
    jd_analysis = []
    if student:
        student_skills = StudentSkill.query.filter_by(student_id=student.id).all()
        student_skill_lookup = {ss.skill.name.lower().strip(): ss for ss in student_skills}

        for jd in jds:
            req_skills = jd.required_skills
            met_count = 0
            weak_count = 0
            missing_count = 0

            breakdown = []
            for rs in req_skills:
                s_name = rs.skill.name
                s_key = s_name.lower().strip()
                req_level = rs.required_level
                is_mand = rs.is_mandatory

                if s_key in student_skill_lookup:
                    st_sk = student_skill_lookup[s_key]
                    curr_level = st_sk.validated_rating if st_sk.is_validated and st_sk.validated_rating > 0 else st_sk.self_rating
                    if curr_level >= req_level:
                        met_count += 1
                        breakdown.append({'skill': s_name, 'status': 'MET', 'current': curr_level, 'required': req_level, 'mandatory': is_mand})
                    else:
                        weak_count += 1
                        breakdown.append({'skill': s_name, 'status': 'WEAK', 'current': curr_level, 'required': req_level, 'mandatory': is_mand})
                else:
                    missing_count += 1
                    breakdown.append({'skill': s_name, 'status': 'MISSING', 'current': 0, 'required': req_level, 'mandatory': is_mand})

            total_req = max(1, len(req_skills))
            compliance_pct = round(((met_count + (0.5 * weak_count)) / total_req) * 100, 1)

            jd_analysis.append({
                'jd': jd,
                'compliance_pct': compliance_pct,
                'met_count': met_count,
                'weak_count': weak_count,
                'missing_count': missing_count,
                'breakdown': breakdown
            })

    companies = Company.query.all()
    roles = JobRole.query.all()

    return render_template(
        'tracker/index.html',
        jd_analysis=jd_analysis,
        companies=companies,
        roles=roles
    )

@tracker_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    companies = Company.query.all()
    roles = JobRole.query.all()

    if request.method == 'POST':
        company_id = request.form.get('company_id')
        role_id = request.form.get('role_id')
        title = request.form.get('title', '').strip()
        location = request.form.get('location', 'India').strip()
        job_type = request.form.get('job_type', 'Full-time Graduate').strip()
        source_url = request.form.get('source_url', '').strip()
        raw_text = request.form.get('raw_text', '').strip()

        if not company_id or not role_id or not title or not raw_text:
            flash('Company, Role, Title, and Job Description text are required.', 'danger')
            return render_template('tracker/add.html', companies=companies, roles=roles)

        # Create Job Description record
        jd = JobDescription(
            company_id=int(company_id),
            role_id=int(role_id),
            title=title,
            location=location,
            job_type=job_type,
            source_url=source_url or 'https://company.com/careers',
            raw_text=raw_text,
            verified_date=datetime.datetime.utcnow(),
            status='active'
        )
        db.session.add(jd)
        db.session.flush()

        # Extract skills automatically using NLP heuristics
        all_skills = Skill.query.all()
        skills_lookup = {s.name.lower().strip(): s for s in all_skills}
        found_tech, _ = ResumeParser._extract_skills(raw_text)

        added_skills = 0
        for sk_str in found_tech:
            sk_key = sk_str.lower().strip()
            if sk_key in skills_lookup:
                jrs = JobRequirementSkill(
                    job_description_id=jd.id,
                    skill_id=skills_lookup[sk_key].id,
                    required_level=3,
                    is_mandatory=True
                )
                db.session.add(jrs)
                added_skills += 1

        db.session.commit()
        flash(f'Job Description added successfully! Extracted {added_skills} required skills.', 'success')
        return redirect(url_for('tracker.index'))

    return render_template('tracker/add.html', companies=companies, roles=roles)
