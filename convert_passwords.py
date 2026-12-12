"""Turn plain-text passwords in the STAFF table into hashes.

Run it ONCE on a database that was loaded before passwords were hashed:

    python convert_passwords.py

Passwords that are already hashes are skipped, so running it twice is safe.
Staff keep logging in with the same passwords as before.
"""
from werkzeug.security import generate_password_hash

from app import create_app
from models import db, Staff

HASH_PREFIXES = ("scrypt:", "pbkdf2:")

app = create_app()
with app.app_context():
    converted = 0
    for staff in Staff.query.all():
        if not staff.password_hash.startswith(HASH_PREFIXES):
            staff.password_hash = generate_password_hash(staff.password_hash)
            converted += 1
    db.session.commit()
    print(f"Converted {converted} password(s). Already hashed: {Staff.query.count() - converted}.")
