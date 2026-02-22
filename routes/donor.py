from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from db import get_db

donor_bp = Blueprint("donor", __name__)


@donor_bp.route("/profile")
@login_required
def profile():
    db = get_db()
    user = db.execute("SELECT * FROM users WHERE id = ?", (current_user.id,)).fetchone()

    donations = db.execute(
        """SELECT * FROM donation_history
           WHERE user_id = ?
           ORDER BY donation_date DESC
           LIMIT 5""",
        (current_user.id,),
    ).fetchall()

    return render_template("profile/view.html", user=user, donations=donations)


@donor_bp.route("/profile/edit", methods=["POST"])
@login_required
def edit_profile():
    name = request.form.get("name", "").strip()
    phone = request.form.get("phone", "").strip()
    city = request.form.get("city", "").strip()
    blood_group = request.form.get("blood_group", "")

    if not all([name, phone, city, blood_group]):
        flash("All fields are required.", "danger")
        return redirect(url_for("donor.profile"))

    db = get_db()
    db.execute(
        """UPDATE users SET name = ?, phone = ?, city = ?, blood_group = ?
           WHERE id = ?""",
        (name, phone, city, blood_group, current_user.id),
    )
    db.commit()
    flash("Profile updated successfully.", "success")
    return redirect(url_for("donor.profile"))


@donor_bp.route("/profile/toggle-donor", methods=["POST"])
@login_required
def toggle_donor():
    db = get_db()
    current_status = db.execute(
        "SELECT is_donor FROM users WHERE id = ?", (current_user.id,)
    ).fetchone()["is_donor"]

    new_status = 0 if current_status else 1
    db.execute(
        "UPDATE users SET is_donor = ? WHERE id = ?", (new_status, current_user.id)
    )
    db.commit()

    if new_status:
        flash("You are now visible as a donor. Thank you!", "success")
    else:
        flash("You are no longer listed as a donor.", "info")

    return redirect(url_for("donor.profile"))


@donor_bp.route("/profile/history")
@login_required
def history():
    db = get_db()
    donations = db.execute(
        """SELECT * FROM donation_history
           WHERE user_id = ?
           ORDER BY donation_date DESC""",
        (current_user.id,),
    ).fetchall()

    return render_template("profile/history.html", donations=donations)


@donor_bp.route("/profile/history/add", methods=["POST"])
@login_required
def add_donation():
    donation_date = request.form.get("donation_date", "").strip()
    location = request.form.get("location", "").strip()
    notes = request.form.get("notes", "").strip()

    if not donation_date:
        flash("Donation date is required.", "danger")
        return redirect(url_for("donor.history"))

    db = get_db()
    db.execute(
        """INSERT INTO donation_history (user_id, donation_date, location, notes)
           VALUES (?, ?, ?, ?)""",
        (current_user.id, donation_date, location, notes),
    )
    db.commit()
    flash("Donation record added.", "success")
    return redirect(url_for("donor.history"))


@donor_bp.route("/profile/history/delete/<int:donation_id>", methods=["POST"])
@login_required
def delete_donation(donation_id):
    db = get_db()
    db.execute(
        "DELETE FROM donation_history WHERE id = ? AND user_id = ?",
        (donation_id, current_user.id),
    )
    db.commit()
    flash("Donation record removed.", "info")
    return redirect(url_for("donor.history"))


@donor_bp.route("/profile/delete", methods=["POST"])
@login_required
def delete_account():
    from flask_login import logout_user

    db = get_db()
    db.execute("DELETE FROM donation_history WHERE user_id = ?", (current_user.id,))
    db.execute("DELETE FROM users WHERE id = ?", (current_user.id,))
    db.commit()
    logout_user()
    flash("Your account has been deleted.", "info")
    return redirect(url_for("home"))
