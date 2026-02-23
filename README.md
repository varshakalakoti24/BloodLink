# BloodLink

A web-based blood donation platform that connects blood donors with people in need. Users can register, manage their donor availability, and search for compatible donors by blood group, city, or name.

Built with Flask, SQLite, and Bootstrap 5.

---

## Features

- **Secure Authentication** -- User registration and login with password hashing (PBKDF2-SHA256), session management via Flask-Login, and httponly cookies.
- **Donor Toggle** -- Registered users can mark themselves as active donors or opt out at any time. Only active donors appear in search results.
- **Smart Search** -- Search donors by blood group, city, or name. Includes a compatibility filter that shows all compatible blood types for a given recipient group.
- **Donation History** -- Users can log and track their past blood donations with date, location, and notes.
- **Live Dashboard** -- Public statistics page showing total active donors, blood group distribution, top cities, and recent registration activity.
- **Profile Management** -- Users can update their profile details or delete their account entirely.

---

## Tech Stack

| Component     | Technology              |
|---------------|-------------------------|
| Backend       | Flask (Python)          |
| Database      | SQLite                  |
| Auth          | Flask-Login + Werkzeug  |
| Frontend      | Jinja2 + Bootstrap 5    |
| Icons         | Bootstrap Icons         |
| Package Mgr   | uv                      |

---

## Prerequisites

- Python 3.12 or higher
- [uv](https://docs.astral.sh/uv/) (Python package manager)

To install uv:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

---

## Installation

1. Clone the repository:

```bash
git clone <repository-url>
cd Blood_Donation
```

2. Install dependencies:

```bash
uv sync
```

This will create a virtual environment and install all required packages (Flask, Flask-Login, python-dotenv).

---

## Running the Application

Start the development server:

```bash
uv run flask --app app run --debug
```

The application will be available at `http://127.0.0.1:5000`.

On first run, the database (`database.db`) is created automatically with all required tables.

---

## Loading Test Data

A seed script is included to populate the database with 1050+ realistic test users and donation records. This is useful for demonstrating the application.

1. Make sure the app has been started at least once (so the database exists).

2. Run the seed script:

```bash
uv run python scripts/seed.py
```

3. The script will generate:
   - 1050 users with Indian names across 25 cities
   - Realistic blood group distribution (O+ most common, AB- least common)
   - Approximately 85% of users marked as active donors
   - 400+ users with donation history records

4. All seeded users share the password `password123`. You can log in with any of the generated email addresses printed at the end of the script output.

---

## Project Structure

```
Blood_Donation/
  app.py              # Application factory and entry point
  config.py           # Flask configuration (secret key, DB path, cookies)
  db.py               # Database helpers (connection, schema, teardown)
  routes/
    __init__.py
    auth.py           # Register, login, logout routes
    donor.py          # Profile, donor toggle, donation history routes
    search.py         # Search with filters, compatibility, pagination
    dashboard.py      # Public statistics dashboard
  templates/
    base.html         # Base layout (navbar, footer, flash messages)
    home.html         # Landing page
    auth/
      login.html      # Login form
      register.html   # Registration form
    profile/
      view.html       # User profile with donor toggle and edit form
      history.html    # Donation history with add/delete
    search.html       # Search page with filters and results
    dashboard.html    # Statistics dashboard with charts
  static/
    css/
      style.css       # Custom styles
  scripts/
    seed.py           # Database seeder (1050+ users)
```

---

## Configuration

The application reads configuration from environment variables. You can create a `.env` file in the project root:

```
SECRET_KEY=your-secret-key-here
```

If no `SECRET_KEY` is set, a random one is generated at startup. For deployment, always set a fixed secret key.

---

## License

This project is part of a college assignment. Feel free to use and modify for educational purposes.
