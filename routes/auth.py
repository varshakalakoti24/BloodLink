from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash

from db import get_db

auth_bp = Blueprint("auth", __name__)


class User:
    """Minimal user class for Flask-Login."""

    def __init__(self, row):
        self.id = row["id"]
        self.name = row["name"]
        self.email = row["email"]
        self.phone = row["phone"]
        self.blood_group = row["blood_group"]
        self.city = row["city"]
        self.is_donor = bool(row["is_donor"])
        self.created_at = row["created_at"]

    @property
    def is_authenticated(self):
        return True

    @property
    def is_active(self):
        return True

    @property
    def is_anonymous(self):
        return False

    def get_id(self):
        return str(self.id)

    @staticmethod
    def get(user_id):
        db = get_db()
        row = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        if row:
            return User(row)
        return None


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("donor.profile"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        blood_group = request.form.get("blood_group", "")
        city = request.form.get("city", "").strip()

        # Validation
        errors = []
        if not all([name, email, phone, password, blood_group, city]):
            errors.append("All fields are required.")
        if password != confirm:
            errors.append("Passwords do not match.")
        if len(password) < 6:
            errors.append("Password must be at least 6 characters.")
        if len(phone) < 10:
            errors.append("Enter a valid phone number.")

        db = get_db()
        existing = db.execute(
            "SELECT id FROM users WHERE email = ?", (email,)
        ).fetchone()
        if existing:
            errors.append("An account with this email already exists.")

        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template(
                "auth/register.html",
                form=dict(
                    name=name,
                    email=email,
                    phone=phone,
                    blood_group=blood_group,
                    city=city,
                ),
            )

        password_hash = generate_password_hash(password)
        db.execute(
            """INSERT INTO users (name, email, phone, password_hash, blood_group, city)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (name, email, phone, password_hash, blood_group, city),
        )
        db.commit()

        # Auto-login after registration
        row = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        login_user(User(row))
        flash("Account created successfully! You are now registered as a donor.", "success")
        return redirect(url_for("donor.profile"))

    return render_template("auth/register.html", form={})


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("donor.profile"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        db = get_db()
        row = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()

        if row and check_password_hash(row["password_hash"], password):
            login_user(User(row), remember=True)
            flash("Welcome back!", "success")
            next_page = request.args.get("next")
            return redirect(next_page or url_for("home"))
        else:
            flash("Invalid email or password.", "danger")
            return render_template("auth/login.html", email=email)

    return render_template("auth/login.html", email="")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("home"))
