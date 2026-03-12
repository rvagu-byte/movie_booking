from flask import Flask
from extensions import db, login_manager

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'cinemax-secret-2026'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cinemax.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to book tickets.'

    with app.app_context():
        import models  # noqa — registers all models with SQLAlchemy

        from routes.auth import auth_bp
        from routes.movies import movies_bp
        from routes.booking import booking_bp
        from routes.admin import admin_bp

        app.register_blueprint(auth_bp)
        app.register_blueprint(movies_bp)
        app.register_blueprint(booking_bp)
        app.register_blueprint(admin_bp)

        db.create_all()

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
