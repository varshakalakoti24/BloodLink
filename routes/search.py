from flask import Blueprint, render_template, request

from db import get_db

search_bp = Blueprint("search", __name__)

# Blood type compatibility: recipient -> compatible donors
COMPATIBILITY = {
    "A+":  ["A+", "A-", "O+", "O-"],
    "A-":  ["A-", "O-"],
    "B+":  ["B+", "B-", "O+", "O-"],
    "B-":  ["B-", "O-"],
    "AB+": ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"],
    "AB-": ["A-", "B-", "AB-", "O-"],
    "O+":  ["O+", "O-"],
    "O-":  ["O-"],
}

BLOOD_GROUPS = ["A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"]
PER_PAGE = 10


@search_bp.route("/search")
def search():
    blood_group = request.args.get("blood_group", "").strip()
    city = request.args.get("city", "").strip()
    name = request.args.get("name", "").strip()
    compatible = request.args.get("compatible", "") == "1"
    page = request.args.get("page", 1, type=int)

    donors = []
    total = 0
    searched = False

    # Only search if at least one filter is provided
    if blood_group or city or name:
        searched = True
        conditions = ["is_donor = 1"]
        params = []

        # Blood group filter (with optional compatibility)
        if blood_group:
            if compatible and blood_group in COMPATIBILITY:
                groups = COMPATIBILITY[blood_group]
                placeholders = ", ".join("?" for _ in groups)
                conditions.append(f"blood_group IN ({placeholders})")
                params.extend(groups)
            else:
                conditions.append("blood_group = ?")
                params.append(blood_group)

        # City filter (partial match)
        if city:
            conditions.append("city LIKE ?")
            params.append(f"%{city}%")

        # Name filter (partial match)
        if name:
            conditions.append("name LIKE ?")
            params.append(f"%{name}%")

        where = " AND ".join(conditions)

        db = get_db()

        # Get total count for pagination
        count_row = db.execute(
            f"SELECT COUNT(*) as cnt FROM users WHERE {where}", params
        ).fetchone()
        total = count_row["cnt"]

        # Paginated results
        offset = (page - 1) * PER_PAGE
        donors = db.execute(
            f"""SELECT name, blood_group, city, phone
                FROM users
                WHERE {where}
                ORDER BY name ASC
                LIMIT ? OFFSET ?""",
            params + [PER_PAGE, offset],
        ).fetchall()

    total_pages = (total + PER_PAGE - 1) // PER_PAGE if total > 0 else 0

    return render_template(
        "search.html",
        donors=donors,
        searched=searched,
        total=total,
        page=page,
        total_pages=total_pages,
        blood_groups=BLOOD_GROUPS,
        # Preserve filters in template
        filters=dict(
            blood_group=blood_group,
            city=city,
            name=name,
            compatible="1" if compatible else "",
        ),
    )
