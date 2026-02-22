from flask import Blueprint, render_template

from db import get_db

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/dashboard")
def dashboard():
    db = get_db()

    # Total active donors
    total_donors = db.execute(
        "SELECT COUNT(*) as cnt FROM users WHERE is_donor = 1"
    ).fetchone()["cnt"]

    # Total registered users
    total_users = db.execute("SELECT COUNT(*) as cnt FROM users").fetchone()["cnt"]

    # Donors by blood group
    blood_stats = db.execute(
        """SELECT blood_group, COUNT(*) as count
           FROM users
           WHERE is_donor = 1
           GROUP BY blood_group
           ORDER BY blood_group"""
    ).fetchall()

    # Donors by city (top 10)
    city_stats = db.execute(
        """SELECT city, COUNT(*) as count
           FROM users
           WHERE is_donor = 1
           GROUP BY LOWER(city)
           ORDER BY count DESC
           LIMIT 10"""
    ).fetchall()

    # Recent registrations (last 7 days)
    recent_count = db.execute(
        """SELECT COUNT(*) as cnt FROM users
           WHERE created_at >= datetime('now', '-7 days')"""
    ).fetchone()["cnt"]

    return render_template(
        "dashboard.html",
        total_donors=total_donors,
        total_users=total_users,
        blood_stats=blood_stats,
        city_stats=city_stats,
        recent_count=recent_count,
    )
