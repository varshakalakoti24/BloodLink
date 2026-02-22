from flask import Flask, render_template
from flask_login import LoginManager

from config import Config
import db as database
from routes.auth import auth_bp, User
from routes.donor import donor_bp
from routes.search import search_bp
from routes.dashboard import dashboard_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    database.init_app(app)

    login_manager = LoginManager()
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please log in to access this page."
    login_manager.login_message_category = "warning"
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.get(int(user_id))

    app.register_blueprint(auth_bp)
    app.register_blueprint(donor_bp)
    app.register_blueprint(search_bp)
    app.register_blueprint(dashboard_bp)

    @app.route("/")
    def home():
        total = 0
        try:
            from db import get_db
            d = get_db()
            total = d.execute(
                "SELECT COUNT(*) as cnt FROM users WHERE is_donor = 1"
            ).fetchone()["cnt"]
        except Exception:
            pass
        return render_template("home.html", total_donors=total)

    return app


app = create_app()

if __name__ == "__main__":
    app.run(port=5001, debug=True)