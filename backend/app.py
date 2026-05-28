from flask import Flask, send_from_directory
from flask_cors import CORS
from backend.config import Config
from backend.models.models import db
from backend.routes.auth    import auth_bp
from backend.routes.profile import profile_bp
from backend.routes.checker import checker_bp
from backend.routes.history import history_bp
import os

def create_app():
    app = Flask(__name__, static_folder='../frontend', static_url_path='')
    app.config.from_object(Config)

    CORS(app)
    db.init_app(app)

    # Register blueprints
    app.register_blueprint(auth_bp,    url_prefix='/api/auth')
    app.register_blueprint(profile_bp, url_prefix='/api/profile')
    app.register_blueprint(checker_bp, url_prefix='/api/check')
    app.register_blueprint(history_bp, url_prefix='/api/history')

    # Serve uploaded files
    @app.route('/uploads/<path:filename>')
    def serve_upload(filename):
        return send_from_directory(
            os.path.join(os.path.dirname(__file__), '..', 'uploads'), filename)

    # Serve frontend pages
    @app.route('/')
    def index():
        return send_from_directory('../frontend', 'index.html')

    @app.route('/<path:path>')
    def static_files(path):
        return send_from_directory('../frontend', path)

    # Create DB tables on first run
    with app.app_context():
        db.create_all()
        print("Database tables ready.")

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)
