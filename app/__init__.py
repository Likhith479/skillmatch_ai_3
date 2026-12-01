import os
from flask import Flask, render_template, session, g
from config import Config
from app.models import db, User, StudentProfile

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    app.url_map.strict_slashes = False

    # Ensure uploads directory exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Initialize extensions
    db.init_app(app)

    # Context processor to inject current logged in user & student into templates
    @app.before_request
    def load_logged_in_user():
        user_id = session.get('user_id')
        if user_id is None:
            g.user = None
            g.student = None
        else:
            g.user = db.session.get(User, user_id)
            if g.user and g.user.role == 'student':
                g.student = StudentProfile.query.filter_by(user_id=g.user.id).first()
            else:
                g.student = None

    @app.context_processor
    def inject_global_vars():
        return {
            'current_user': g.user,
            'current_student': g.student,
            'app_name': 'SkillMatch AI 3.0',
            'version': '3.0'
        }

    # Register Blueprints
    from app.routes.main import main_bp
    from app.routes.auth import auth_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.resume import resume_bp
    from app.routes.companies import companies_bp
    from app.routes.tracker import tracker_bp
    from app.routes.gap_analysis import gap_bp
    from app.routes.roadmap import roadmap_bp
    from app.routes.validation import validation_bp
    from app.routes.career_compare import compare_bp
    from app.routes.placement import placement_bp
    from app.routes.admin import admin_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(dashboard_bp, url_prefix='/dashboard')
    app.register_blueprint(resume_bp, url_prefix='/resume')
    app.register_blueprint(companies_bp, url_prefix='/companies')
    app.register_blueprint(tracker_bp, url_prefix='/tracker')
    app.register_blueprint(gap_bp, url_prefix='/gap-analysis')
    app.register_blueprint(roadmap_bp, url_prefix='/roadmap')
    app.register_blueprint(validation_bp, url_prefix='/validation')
    app.register_blueprint(compare_bp, url_prefix='/career')
    app.register_blueprint(placement_bp, url_prefix='/placement')
    app.register_blueprint(admin_bp, url_prefix='/admin')

    # Error Handlers
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def internal_server_error(e):
        return render_template('errors/500.html'), 500

    @app.errorhandler(403)
    def forbidden(e):
        return render_template('errors/403.html'), 403

    # Jinja filters
    @app.template_filter('datetimeformat')
    def datetimeformat(value, format='%b %d, %Y'):
        if value is None:
            return ""
        return value.strftime(format)

    @app.template_filter('status_badge')
    def status_badge(status):
        badges = {
            'VERIFIED': 'badge-success',
            'NEEDS REVIEW': 'badge-warning',
            'EXPIRED': 'badge-danger',
            'UNAVAILABLE': 'badge-secondary'
        }
        return badges.get(status, 'badge-secondary')

    return app
