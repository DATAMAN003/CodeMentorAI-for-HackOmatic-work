"""
CodeMentor AI - Professional Flask Application
"""

from flask import Flask
import os
from dotenv import load_dotenv

# Try to import CORS, but continue without it
try:
    from flask_cors import CORS
    CORS_AVAILABLE = True
except ImportError:
    CORS_AVAILABLE = False

def create_app():
    """Application factory pattern"""
    # Get the parent directory (where templates folder is)
    import os
    parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    # Load environment variables from .env at project root (non-fatal if missing)
    env_path = os.path.join(parent_dir, '.env')
    try:
        load_dotenv(env_path)
    except Exception:
        pass
    
    app = Flask(__name__, 
                template_folder=os.path.join(parent_dir, 'templates'),
                static_folder=os.path.join(parent_dir, 'static'))
    
    # Configuration
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'codementor-ai-secret-key-2024')
    app.config['DATABASE'] = os.environ.get('DATABASE_URL', 'sqlite:///codementor.db')
    app.config['DEBUG'] = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    
    # Enable CORS if available
    if CORS_AVAILABLE:
        CORS(app)
    
    # Register blueprints
    from .routes import main_bp, api_bp, auth_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp, url_prefix='/api')
    app.register_blueprint(auth_bp, url_prefix='/auth')
    
    # Initialize database
    from .database import init_db
    with app.app_context():
        init_db()
    
    return app