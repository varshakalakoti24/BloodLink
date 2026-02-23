"""
Seed script to populate the database with realistic test data.
Generates 1000+ random users with varied blood groups, cities, and donor statuses.

Usage:
    uv run python scripts/seed.py
"""

import sqlite3
import os
import random
import string
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from werkzeug.security import generate_password_hash

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database.db")

BLOOD_GROUPS = ["A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"]

BLOOD_GROUP_WEIGHTS = [30, 6, 25, 2, 35, 5, 5, 1]

CITIES = [
    "Bangalore", "Mumbai", "Delhi", "Chennai", "Hyderabad",
    "Pune", "Kolkata", "Ahmedabad", "Jaipur", "Lucknow",
    "Kochi", "Chandigarh", "Indore", "Bhopal", "Coimbatore",
    "Mysore", "Nagpur", "Visakhapatnam", "Surat", "Vadodara",
    "Thiruvananthapuram", "Mangalore", "Hubli", "Belgaum", "Dharwad",
]

FIRST_NAMES = [
    "Aarav", "Aditi", "Akash", "Ananya", "Arjun",
    "Bhavya", "Chandra", "Deepa", "Dev", "Divya",
    "Esha", "Ganesh", "Harini", "Ishaan", "Isha",
    "Jayesh", "Kavya", "Krishna", "Lakshmi", "Madhav",
    "Meera", "Nandini", "Nikhil", "Priya", "Pranav",
    "Rahul", "Riya", "Rohan", "Sahana", "Sanjay",
    "Shreya", "Suresh", "Tanvi", "Varun", "Vaishnavi",
    "Vivek", "Yamini", "Yash", "Aditya", "Anjali",
    "Amit", "Neha", "Pooja", "Raj", "Sneha",
    "Vikram", "Swathi", "Karthik", "Manisha", "Sunil",
]

LAST_NAMES = [
    "Sharma", "Verma", "Patel", "Reddy", "Kumar",
    "Gupta", "Singh", "Nair", "Iyer", "Rao",
    "Joshi", "Desai", "Kulkarni", "Shetty", "Menon",
    "Mishra", "Pillai", "Agarwal", "Bhat", "Hegde",
    "Patil", "Kapoor", "Malhotra", "Chauhan", "Tiwari",
    "Pandey", "Saxena", "Mehta", "Shah", "Das",
]

DONATION_LOCATIONS = [
    "Red Cross Blood Bank", "City Hospital", "Government Hospital",
    "Apollo Blood Bank", "Community Health Centre", "District Hospital",
    "Medical College Hospital", "Lions Blood Bank", "Rotary Blood Centre",
    "Primary Health Centre",
]


def generate_phone():
    return "9" + "".join(random.choices(string.digits, k=9))


def generate_email(first, last, index):
    domains = ["gmail.com", "yahoo.com", "outlook.com", "mail.com"]
    return f"{first.lower()}.{last.lower()}{index}@{random.choice(domains)}"


def seed_database(user_count=1050):
    if not os.path.exists(DB_PATH):
        print(f"Error: Database not found at {DB_PATH}")
        print("Start the app first with 'uv run flask --app app run' to create the database.")
        sys.exit(1)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    existing = cursor.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    if existing > 0:
        print(f"Database already has {existing} users.")
        response = input("Do you want to clear existing data and reseed? (y/N): ").strip().lower()
        if response != "y":
            print("Aborted.")
            conn.close()
            return
        cursor.execute("DELETE FROM donation_history")
        cursor.execute("DELETE FROM users")
        conn.commit()
        print("Cleared existing data.")

    print(f"Seeding {user_count} users...")

    password_hash = generate_password_hash("password123")

    users = []
    for i in range(user_count):
        first = random.choice(FIRST_NAMES)
        last = random.choice(LAST_NAMES)
        name = f"{first} {last}"
        email = generate_email(first, last, i)
        phone = generate_phone()
        blood_group = random.choices(BLOOD_GROUPS, weights=BLOOD_GROUP_WEIGHTS, k=1)[0]
        city = random.choice(CITIES)
        is_donor = 1 if random.random() < 0.85 else 0

        users.append((name, email, phone, password_hash, blood_group, city, is_donor))

    cursor.executemany(
        """INSERT INTO users (name, email, phone, password_hash, blood_group, city, is_donor)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        users,
    )

    print(f"Inserted {user_count} users.")

    donation_count = 0
    user_ids = [row[0] for row in cursor.execute("SELECT id FROM users").fetchall()]

    donors_with_history = random.sample(user_ids, min(400, len(user_ids)))

    donations = []
    for uid in donors_with_history:
        num_donations = random.randint(1, 5)
        for _ in range(num_donations):
            year = random.choice([2023, 2024, 2025, 2026])
            month = random.randint(1, 12)
            day = random.randint(1, 28)
            date = f"{year}-{month:02d}-{day:02d}"
            location = random.choice(DONATION_LOCATIONS)
            notes = random.choice(["", "", "", "Routine donation", "Camp donation", "Emergency request"])

            donations.append((uid, date, location, notes))
            donation_count += 1

    cursor.executemany(
        """INSERT INTO donation_history (user_id, donation_date, location, notes)
           VALUES (?, ?, ?, ?)""",
        donations,
    )

    conn.commit()

    active = cursor.execute("SELECT COUNT(*) FROM users WHERE is_donor = 1").fetchone()[0]
    inactive = cursor.execute("SELECT COUNT(*) FROM users WHERE is_donor = 0").fetchone()[0]
    total_donations = cursor.execute("SELECT COUNT(*) FROM donation_history").fetchone()[0]

    print()
    print("Seed complete:")
    print(f"  Total users:     {user_count}")
    print(f"  Active donors:   {active}")
    print(f"  Inactive users:  {inactive}")
    print(f"  Donation records: {total_donations}")
    print()
    print("All seeded users have the password: password123")
    print("You can log in with any email, e.g. the first user's email.")

    sample = cursor.execute("SELECT email FROM users LIMIT 3").fetchall()
    for row in sample:
        print(f"  {row[0]}")

    conn.close()


if __name__ == "__main__":
    seed_database()
