import os
import sys

# Ensure current project directory is in python search path
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from app import create_app
from app.models import db, ensure_schema_upgrades
from app.services.seed_data import seed_database

app = create_app()

with app.app_context():
    # Ensure all tables & new columns exist safely without breaking existing DBs
    ensure_schema_upgrades()
    # Seed realistic verified datasets if empty
    seed_database()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5050))
    debug = os.environ.get('FLASK_DEBUG', 'False').lower() in ('true', '1')
    print(f"SkillMatch AI 3.0 server running on http://127.0.0.1:{port} ...")
    app.run(host='0.0.0.0', port=port, debug=debug, use_reloader=False)
