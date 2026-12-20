import os
from flask import Flask, jsonify, render_template
from config import Config
from models import db
from database.seed import seed_database
from ml_models.career_model import get_ml_engine
from routes import load_logged_in_user
from routes.auth import auth_bp
from routes.dashboard import dashboard_bp
from routes.resume import resume_bp
from routes.career import career_bp
from routes.interview import interview_bp
from routes.coding import coding_bp
from routes.aptitude import aptitude_bp
from routes.admin import admin_bp


def create_app(test_config=None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    os.makedirs(app.config["DATABASE_DIR"], exist_ok=True)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    os.makedirs(app.config["ML_ARTIFACTS_DIR"], exist_ok=True)

    db.init_app(app)

    app.before_request(load_logged_in_user)

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(resume_bp)
    app.register_blueprint(career_bp)
    app.register_blueprint(interview_bp)
    app.register_blueprint(coding_bp)
    app.register_blueprint(aptitude_bp)
    app.register_blueprint(admin_bp)

    @app.errorhandler(404)
    def not_found(err):
        return render_template("error.html", code=404, message="The requested page could not be found."), 404

    @app.errorhandler(500)
    def server_error(err):
        return render_template("error.html", code=500, message="An unexpected server error occurred."), 500

    @app.errorhandler(413)
    def too_large(err):
        return jsonify({"error": "Uploaded file exceeds 10 MB limit."}), 413

    with app.app_context():
        db.create_all()
        seed_database()
        get_ml_engine()

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
