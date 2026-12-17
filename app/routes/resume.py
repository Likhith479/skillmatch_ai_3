import os
import re
import json
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, g, Response
from werkzeug.utils import secure_filename
from app.routes.auth import login_required
from app.models import db, Skill, StudentSkill, ValidatedSkill, JobRole, MatchHistory
from app.ai.resume_parser import ResumeParser
from app.ai.resume_optimizer import VerifiedResumeOptimizer
from app.ai.skill_matcher import SkillMatcher
from app.ai.ats_scorer import ATSScorer
from app.services.profile_integrations import ProfileIntegrationService
from app.services.company_intelligence import CompanyIntelligenceService
from app.services.certificate_service import CertificateService

resume_bp = Blueprint('resume', __name__)

def allowed_file(filename):
    allowed = current_app.config.get('ALLOWED_EXTENSIONS', {'pdf', 'txt'})
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed

@resume_bp.route('/')
@login_required
def index():
    student = g.student
    parsed_data = None
    if student and student.resume_parsed_data:
        try:
            parsed_data = json.loads(student.resume_parsed_data)
        except Exception:
            parsed_data = None
    return render_template('resume/upload.html', student=student, parsed_data=parsed_data)

@resume_bp.route('/upload', methods=['POST'])
@login_required
def upload():
    student = g.student
    if not student:
        flash('Student profile not found.', 'danger')
        return redirect(url_for('dashboard.index'))

    # Check for text paste or file upload
    resume_text_input = request.form.get('resume_text', '').strip()
    file = request.files.get('resume_file')

    extracted_text = ""
    saved_filename = None

    if file and file.filename != '':
        if not allowed_file(file.filename):
            flash('Invalid file format. Please upload a .pdf or .txt resume.', 'danger')
            return redirect(url_for('resume.index'))

        filename = secure_filename(f"resume_{student.id}_{file.filename}")
        os.makedirs(current_app.config['UPLOAD_FOLDER'], exist_ok=True)
        file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        saved_filename = filename

        try:
            extracted_text = ResumeParser.extract_text_from_file(file_path)
        except Exception as e:
            flash(f'Error extracting text from resume: {str(e)}', 'danger')
            return redirect(url_for('resume.index'))

        if not extracted_text.strip() and filename.lower().endswith('.pdf'):
            flash('Could not extract selectable text from this PDF (it may be a scanned image). Please upload a text-based PDF/TXT or paste your resume text.', 'warning')
            return redirect(url_for('resume.index'))

    elif resume_text_input:
        extracted_text = resume_text_input
        saved_filename = f"manual_paste_{student.id}.txt"
        os.makedirs(current_app.config['UPLOAD_FOLDER'], exist_ok=True)
        file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], saved_filename)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(extracted_text)
    else:
        flash('Please select a resume file or paste your resume text.', 'warning')
        return redirect(url_for('resume.index'))

    if len(extracted_text.strip()) < 50:
        flash('Extracted resume text is too short (< 50 characters). Please provide a complete resume document.', 'warning')
        return redirect(url_for('resume.index'))

    # Run AI Resume Parser
    parsed_result = ResumeParser.parse_resume(extracted_text)

    # Validate that the uploaded document is actually a resume/CV (not an unrelated sheet)
    is_valid_resume, _, invalid_reason = ResumeParser.validate_resume_document(extracted_text, parsed_result)
    if not is_valid_resume:
        flash(invalid_reason, 'warning')
        return redirect(url_for('resume.index'))

    # Update Student Profile with extracted data
    student.resume_filename = saved_filename
    student.resume_extracted_text = extracted_text
    student.resume_parsed_data = json.dumps(parsed_result)

    # Sync Education & Handle details ONLY when genuinely detected (never overwrite with fake defaults)
    edu = parsed_result.get('education', {})
    if edu.get('institution') and edu.get('institution') != 'Not detected' and student.college in ('Engineering College', 'Not detected', 'National Institute of Technology', None, ''):
        student.college = edu['institution']
    if edu.get('graduation_year'):
        student.graduation_year = edu['graduation_year']
    if edu.get('cgpa') is not None:
        student.cgpa = edu['cgpa']

    extracted_handles = ProfileIntegrationService.extract_handles_from_resume(extracted_text)
    if extracted_handles.get('github'):
        student.github_username = extracted_handles['github']
    if extracted_handles.get('leetcode'):
        student.leetcode_username = extracted_handles['leetcode']
    if extracted_handles.get('linkedin_url'):
        student.linkedin_url = extracted_handles['linkedin_url']

    # Sync extracted skills into student_skills table with safe alias matching
    all_extracted_skills = parsed_result.get('all_skills', [])
    skills_in_db = Skill.query.all()
    skills_lookup = {s.name.lower().strip(): s for s in skills_in_db}

    skill_aliases = {
        'c': 'c',
        'c++': 'c++',
        'dsa': 'data structures & algorithms',
        'data structures': 'data structures & algorithms',
        'algorithms': 'data structures & algorithms',
        'dbms': 'dbms & sql queries',
        'os': 'operating systems',
        'operating systems': 'operating systems',
        'oops': 'object-oriented programming (oops)',
        'object oriented programming': 'object-oriented programming (oops)',
        'networking': 'computer networks',
        'react': 'react.js',
        'node.js': 'node.js & express',
        'nodejs': 'node.js & express',
        'express': 'node.js & express',
        'express.js': 'node.js & express',
        'html5': 'html5 & css3',
        'html': 'html5 & css3',
        'css3': 'html5 & css3',
        'css': 'html5 & css3',
        'bootstrap': 'bootstrap 5',
        'postgres': 'postgresql',
        'aws': 'aws cloud fundamentals',
        'ml': 'machine learning algorithms',
        'machine learning': 'machine learning algorithms',
        'deep learning': 'deep learning & neural networks',
        'nlp': 'natural language processing (nlp)',
        'natural language processing': 'natural language processing (nlp)',
        'pandas': 'data analysis & pandas',
        'numpy': 'data analysis & pandas',
        'cybersecurity': 'cybersecurity fundamentals',
        'rest api': 'rest api design & testing',
        'api testing': 'software testing & qa',
        'unit testing': 'software testing & qa',
        'github': 'git & github',
        'git': 'git & github',
        'linux': 'linux & shell scripting',
        'agile': 'software engineering & sdlc',
        'scrum': 'software engineering & sdlc',
        'software engineering': 'software engineering & sdlc',
        'ci/cd': 'ci/cd pipelines',
        'problem solving': 'problem solving & analytical thinking',
        'communication': 'technical communication',
    }

    new_skills_added = 0
    for sk_name in all_extracted_skills:
        sk_key = sk_name.lower().strip()
        canonical_key = skill_aliases.get(sk_key, sk_key)
        matched_sk = skills_lookup.get(canonical_key)

        # Whole-token fallback ONLY for specific multi-character names (prevents 'c' matching 'javascript')
        if not matched_sk and len(sk_key) >= 4:
            for db_k, db_obj in skills_lookup.items():
                if re.search(rf'(?<!\w){re.escape(sk_key)}(?!\w)', db_k):
                    matched_sk = db_obj
                    break

        if matched_sk:
            existing_ss = StudentSkill.query.filter_by(student_id=student.id, skill_id=matched_sk.id).first()
            if not existing_ss:
                new_ss = StudentSkill(
                    student_id=student.id,
                    skill_id=matched_sk.id,
                    self_rating=3,
                    validated_rating=0,
                    is_validated=False,
                    source='resume'
                )
                db.session.add(new_ss)
                new_skills_added += 1

    db.session.flush()

    # Keep career readiness score immediately synchronized for navbar & reports
    target_role = student.target_role or JobRole.query.first()
    if target_role:
        refreshed_skills = StudentSkill.query.filter_by(student_id=student.id).all()
        skills_map = {ss.skill.name: {
            'self_rating': ss.self_rating,
            'validated_rating': ss.validated_rating,
            'is_validated': ss.is_validated
        } for ss in refreshed_skills}
        role_skills_list = [{
            'name': rs.skill.name,
            'importance': rs.importance,
            'required_proficiency': rs.required_proficiency,
            'weight': rs.weight
        } for rs in target_role.role_skills]
        m_res = SkillMatcher().compute_match(
            candidate_text=f"{student.bio or ''} {extracted_text}",
            student_skills_map=skills_map,
            role_title=target_role.title,
            role_description=target_role.description or "",
            role_skills_list=role_skills_list
        )
        student.career_readiness_score = m_res['match_score']

    db.session.commit()

    flash(f'Resume analyzed successfully! Identified {len(parsed_result.get("technical_skills", []))} technical skills and added {new_skills_added} new skills to your profile.', 'success')
    return redirect(url_for('resume.results'))

@resume_bp.route('/results')
@login_required
def results():
    student = g.student
    if not student or not student.resume_parsed_data:
        flash('No resume has been analyzed yet. Please upload your resume first.', 'info')
        return redirect(url_for('resume.index'))

    parsed_data = json.loads(student.resume_parsed_data)
    target_role = student.target_role or JobRole.query.first()

    # Calculate match with explainable AI
    student_skills = StudentSkill.query.filter_by(student_id=student.id).all()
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
        candidate_text=f"{student.bio or ''} {student.resume_extracted_text or ''}",
        student_skills_map=skills_map,
        role_title=target_role.title if target_role else "",
        role_description=target_role.description if target_role else "",
        role_skills_list=role_skills_list
    )
    student.career_readiness_score = match_result['match_score']
    db.session.commit()

    # Perform ATS Audit (including target role keyword check) & GitHub/LeetCode Evaluation
    role_skill_names = [rs['name'] for rs in role_skills_list]
    ats_audit = ATSScorer.audit_resume(
        student.resume_extracted_text or "",
        parsed_data,
        target_role_skills=role_skill_names
    )
    handles = ProfileIntegrationService.extract_handles_from_resume(student.resume_extracted_text or "")
    github_handle = student.github_username or handles.get('github')
    leetcode_handle = student.leetcode_username or handles.get('leetcode')

    github_stats = ProfileIntegrationService.get_github_metrics(github_handle)
    leetcode_stats = ProfileIntegrationService.get_leetcode_metrics(leetcode_handle)
    endorsements = ProfileIntegrationService.map_metrics_to_skill_endorsements(leetcode_stats, github_stats)

    target_company = student.target_company
    comp_slug = target_company.slug if target_company else 'flipkart'
    comp_name = target_company.name if target_company else 'Flipkart'
    target_company_intelligence = CompanyIntelligenceService.get_intelligence(comp_slug, comp_name)
    project_recommendation = CompanyIntelligenceService.recommend_for_student(
        company_slug=comp_slug,
        company_name=comp_name,
        role_title=target_role.title if target_role else "Backend Developer",
        missing_skills=match_result.get('missing_skills', []),
        partial_skills=match_result.get('partial_skills', [])
    )

    return render_template(
        'resume/results.html',
        student=student,
        parsed_data=parsed_data,
        target_role=target_role,
        target_company=target_company,
        target_company_intelligence=target_company_intelligence,
        project_recommendation=project_recommendation,
        match_result=match_result,
        ats_audit=ats_audit,
        github_stats=github_stats,
        leetcode_stats=leetcode_stats,
        endorsements=endorsements
    )


def _compute_student_optimized_resume(student, role_id_param=None):
    parsed_data = json.loads(student.resume_parsed_data)
    roles = JobRole.query.order_by(JobRole.title).all()
    target_role = db.session.get(JobRole, role_id_param) if role_id_param else None
    if not target_role:
        target_role = student.target_role or (roles[0] if roles else None)

    role_skills = [rs.skill.name for rs in target_role.role_skills] if target_role else []

    val_rows = ValidatedSkill.query.filter_by(student_id=student.id).all()
    validated_list = []
    for vs in val_rows:
        cert_id = CertificateService.generate_cert_id(vs.assessment_attempt_id) if vs.assessment_attempt_id else None
        validated_list.append({
            'skill_name': vs.skill.name,
            'proficiency_level': vs.proficiency_level,
            'badge_name': vs.badge_name,
            'score_percentage': vs.score_percentage,
            'cert_id': cert_id
        })

    handles = ProfileIntegrationService.extract_handles_from_resume(student.resume_extracted_text or "")
    github_handle = student.github_username or handles.get('github')
    leetcode_handle = student.leetcode_username or handles.get('leetcode')

    github_stats = ProfileIntegrationService.get_github_metrics(github_handle)
    leetcode_stats = ProfileIntegrationService.get_leetcode_metrics(leetcode_handle)
    endorsements = ProfileIntegrationService.map_metrics_to_skill_endorsements(leetcode_stats, github_stats)

    profile_meta = {
        'full_name': student.user.full_name if student.user else None,
        'email': student.user.email if student.user else None,
        'degree': (parsed_data.get('education') or {}).get('degree') or student.branch,
        'college': student.college,
        'graduation_year': student.graduation_year,
        'cgpa': student.cgpa,
        'github_url': f"https://github.com/{ProfileIntegrationService._clean_handle(github_handle, 'github.com')}" if github_handle else None,
        'leetcode_url': f"https://leetcode.com/u/{ProfileIntegrationService._clean_handle(leetcode_handle, 'leetcode.com')}" if leetcode_handle else None,
        'linkedin_url': student.linkedin_url or handles.get('linkedin_url')
    }

    opt = VerifiedResumeOptimizer.build_verified_resume(
        raw_resume_text=student.resume_extracted_text or "",
        parsed_data=parsed_data,
        profile_meta=profile_meta,
        validated_skills=validated_list,
        target_role_title=target_role.title if target_role else "Software Developer",
        target_role_skills=role_skills,
        github_stats=github_stats,
        leetcode_stats=leetcode_stats,
        endorsements=endorsements
    )
    return roles, target_role, opt


@resume_bp.route('/optimizer')
@login_required
def optimizer():
    student = g.student
    if not student or not student.resume_parsed_data:
        flash('Please upload or analyze your resume first before running the Verified Resume Optimizer.', 'info')
        return redirect(url_for('resume.index'))

    role_id_param = request.args.get('role_id', type=int)
    roles, target_role, opt = _compute_student_optimized_resume(student, role_id_param)
    return render_template(
        'resume/optimizer.html',
        student=student,
        roles=roles,
        target_role=target_role,
        opt=opt
    )


@resume_bp.route('/optimizer/download')
@login_required
def download_optimized():
    student = g.student
    if not student or not student.resume_parsed_data:
        return redirect(url_for('resume.index'))

    role_id_param = request.args.get('role_id', type=int)
    _, _, opt = _compute_student_optimized_resume(student, role_id_param)
    return Response(
        opt['optimized_text'],
        mimetype='text/plain',
        headers={'Content-Disposition': 'attachment; filename=Verified_Optimized_Resume.txt'}
    )
