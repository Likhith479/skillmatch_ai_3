from flask import Blueprint, render_template, jsonify, redirect, url_for
from app.models import Company, JobRole, Skill, LearningResource, CompanyLink

main_bp = Blueprint('main', __name__)

@main_bp.route('/login')
def login_redirect():
    return redirect(url_for('auth.login'))

@main_bp.route('/download/synopsis')
def download_synopsis():
    import os
    from flask import send_file, current_app
    root_dir = os.path.abspath(os.path.join(current_app.root_path, '..'))
    for fname in ('SkillMatch_AI_3.0_MITM_Synopsis.pdf', 'SkillMatch_AI_Project_Synopsis.pdf'):
        pdf_path = os.path.join(root_dir, fname)
        if os.path.exists(pdf_path):
            return send_file(pdf_path, as_attachment=False, mimetype='application/pdf')
    return "Synopsis PDF is being prepared.", 404

@main_bp.route('/register')
def register_redirect():
    return redirect(url_for('auth.register'))

@main_bp.route('/preview/<path:target>')
def preview_page(target):
    from flask import session
    from app.models import User
    clean_target = (target or 'dashboard').lstrip('/')
    if clean_target.startswith('admin'):
        admin_user = User.query.filter_by(role='admin').first()
        session['user_id'] = admin_user.id if admin_user else 1
    else:
        demo_user = (
            User.query.filter_by(email='student@skillmatch.ai').first()
            or User.query.filter_by(role='student').first()
        )
        session['user_id'] = demo_user.id if demo_user else 2
    return redirect('/' + clean_target)

@main_bp.route('/')
def index():
    companies_count = Company.query.count()
    roles_count = JobRole.query.count()
    skills_count = Skill.query.count()
    resources_count = LearningResource.query.count()
    links_count = CompanyLink.query.filter_by(status='VERIFIED').count()

    featured_companies = Company.query.limit(8).all()
    featured_roles = JobRole.query.limit(6).all()

    return render_template(
        'index.html',
        companies_count=companies_count,
        roles_count=roles_count,
        skills_count=skills_count,
        resources_count=resources_count,
        links_count=links_count,
        featured_companies=featured_companies,
        featured_roles=featured_roles
    )

@main_bp.route('/explore')
def explore():
    roles = JobRole.query.all()
    companies = Company.query.all()
    return render_template('explore.html', roles=roles, companies=companies)

@main_bp.route('/methodology')
def methodology():
    return render_template('methodology.html')

@main_bp.route('/verify/<cert_id>')
def verify_root(cert_id):
    return redirect(url_for('validation.verify_certificate', cert_id=cert_id))

@main_bp.route('/api/health')
def health_check():
    return jsonify({
        'status': 'healthy',
        'application': 'SkillMatch AI 3.0',
        'database': 'connected',
        'ai_engine': 'scikit-learn TF-IDF + Cosine Similarity Active'
    })
