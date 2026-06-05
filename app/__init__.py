from flask import Flask, render_template
from app.extensions import db, login_manager


def create_app(config_class="config.Config"):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    login_manager.init_app(app)

    from app.auth import bp as auth_bp
    app.register_blueprint(auth_bp)

    from app.main import bp as main_bp
    app.register_blueprint(main_bp)

    from app.exercises import bp as exercises_bp
    app.register_blueprint(exercises_bp)

    from app.placement import bp as placement_bp
    app.register_blueprint(placement_bp)

    from app.profile import bp as profile_bp
    app.register_blueprint(profile_bp)

    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        return render_template("errors/500.html"), 500

    with app.app_context():
        from . import models  # noqa: F401
        db.create_all()

    return app
