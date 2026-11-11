import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'skillmatch-ai-3-super-secret-key-2026')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', f"sqlite:///{os.path.join(BASE_DIR, 'skillmatch_ai.db')}")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'app', 'static', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max resume upload
    ALLOWED_EXTENSIONS = {'pdf', 'txt'}
    
    # AI Engine settings
    TFIDF_MAX_FEATURES = 1000
    TFIDF_NGRAM_RANGE = (1, 2)
    SKILL_MATCH_THRESHOLD = 0.65
    
    # Link verification cache TTL (seconds)
    LINK_VERIFY_CACHE_TTL = 86400  # 24 hours
