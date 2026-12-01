from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, g
from app.models import db, User, StudentProfile, JobRole, Company, Skill, StudentSkill

auth_bp = Blueprint('auth', __name__)

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if g.user is None:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('auth.login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if g.user is None or g.user.role != 'admin':
            flash('Administrator privileges required.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if g.user:
        if g.user.role == 'admin':
            return redirect(url_for('admin.index'))
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        remember = bool(request.form.get('remember'))

        if not email or not password:
            flash('Please enter both email and password.', 'danger')
            return render_template('auth/login.html')

        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            session.clear()
            session['user_id'] = user.id
            session.permanent = remember
            flash(f'Welcome back, {user.full_name}!', 'success')

            next_url = request.args.get('next')
            if next_url and next_url.startswith('/'):
                return redirect(next_url)
            if user.role == 'admin':
                return redirect(url_for('admin.index'))
            return redirect(url_for('dashboard.index'))
        else:
            flash('Invalid email address or password. Please try again.', 'danger')

    return render_template('auth/login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if g.user:
        return redirect(url_for('dashboard.index'))

    roles = JobRole.query.all()
    companies = Company.query.all()

    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        college = request.form.get('college', '').strip()
        branch = request.form.get('branch', '').strip()
        try:
            graduation_year = int(request.form.get('graduation_year') or 2026)
        except ValueError:
            graduation_year = 2026
        try:
            cgpa = max(0.0, min(10.0, float(request.form.get('cgpa') or 8.0)))
        except ValueError:
            cgpa = 8.0
        target_role_id = request.form.get('target_role_id')
        target_company_id = request.form.get('target_company_id')

        # Validation
        if not full_name or not email or not password:
            flash('Full name, email, and password are required fields.', 'danger')
            return render_template('auth/register.html', roles=roles, companies=companies)

        if password != confirm_password:
            flash('Passwords do not match. Please verify and re-enter.', 'danger')
            return render_template('auth/register.html', roles=roles, companies=companies)

        if len(password) < 6:
            flash('Password must be at least 6 characters long.', 'danger')
            return render_template('auth/register.html', roles=roles, companies=companies)

        existing = User.query.filter_by(email=email).first()
        if existing:
            flash('An account with this email already exists. Please log in.', 'warning')
            return redirect(url_for('auth.login'))

        # Create user
        new_user = User(
            email=email,
            full_name=full_name,
            role='student',
            is_active=True
        )
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.flush()

        # Create profile
        profile = StudentProfile(
            user_id=new_user.id,
            college=college or 'Engineering College',
            branch=branch or 'Computer Science and Engineering',
            graduation_year=graduation_year,
            cgpa=cgpa,
            target_role_id=int(target_role_id) if target_role_id else None,
            target_company_id=int(target_company_id) if target_company_id else None,
            career_readiness_score=40.0
        )
        db.session.add(profile)
        db.session.flush()

        # Seed initial starter skills
        starter_skills = ['Python', 'SQL', 'Data Structures & Algorithms', 'HTML5 & CSS3', 'Git & GitHub']
        for s_name in starter_skills:
            sk = Skill.query.filter_by(name=s_name).first()
            if sk:
                st_sk = StudentSkill(
                    student_id=profile.id,
                    skill_id=sk.id,
                    self_rating=2,
                    validated_rating=0,
                    is_validated=False,
                    source='manual'
                )
                db.session.add(st_sk)

        db.session.commit()

        session['user_id'] = new_user.id
        flash('Account created successfully! Welcome to SkillMatch AI 3.0.', 'success')
        return redirect(url_for('dashboard.index'))

    return render_template('auth/register.html', roles=roles, companies=companies)

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out safely.', 'info')
    return redirect(url_for('main.index'))

@auth_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    student = g.student
    roles = JobRole.query.all()
    companies = Company.query.all()

    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        college = request.form.get('college', '').strip()
        branch = request.form.get('branch', '').strip()
        try:
            graduation_year = int(request.form.get('graduation_year') or 2026)
        except ValueError:
            graduation_year = 2026
        try:
            cgpa = max(0.0, min(10.0, float(request.form.get('cgpa') or 8.0)))
        except ValueError:
            cgpa = 8.0
        target_role_id = request.form.get('target_role_id')
        target_company_id = request.form.get('target_company_id')
        preferred_location = request.form.get('preferred_location', '').strip()
        github_username = request.form.get('github_username', '').strip().lstrip('@')
        leetcode_username = request.form.get('leetcode_username', '').strip().lstrip('@')
        linkedin_url = request.form.get('linkedin_url', '').strip()
        bio = request.form.get('bio', '').strip()

        if full_name:
            g.user.full_name = full_name
        if student:
            student.college = college
            student.branch = branch
            student.graduation_year = graduation_year
            student.cgpa = cgpa
            student.target_role_id = int(target_role_id) if target_role_id else None
            student.target_company_id = int(target_company_id) if target_company_id else None
            student.preferred_location = preferred_location
            student.github_username = github_username or None
            student.leetcode_username = leetcode_username or None
            student.linkedin_url = linkedin_url or None
            student.bio = bio

        db.session.commit()
        flash('Your profile has been updated successfully.', 'success')
        return redirect(url_for('auth.profile'))

    return render_template('auth/profile.html', student=student, roles=roles, companies=companies)
