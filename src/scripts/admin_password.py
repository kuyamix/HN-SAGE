# src/scripts/admin_password.py
"""Reset the administrator password and role from the environment.

Usage (Railway console or local shell):
    python -m src.scripts.admin_password
"""
import sys

from passlib.context import CryptContext

from src.config import ADMIN_PASSWORD, ADMIN_USERNAME
from src.db import get_db, migrate


def main() -> int:
    ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")
    migrate()

    with get_db() as conn:
        row = conn.execute(
            "SELECT id FROM users WHERE username = ?", (ADMIN_USERNAME,)
        ).fetchone()

        if row is None:
            print(
                f"No user named {ADMIN_USERNAME!r}. Start the app once so it "
                "gets seeded, then run this again."
            )
            return 1

        conn.execute(
            "UPDATE users SET password_hash = ?, role = 'admin' WHERE username = ?",
            (ctx.hash(ADMIN_PASSWORD), ADMIN_USERNAME),
        )

    print(f"Password and role updated for {ADMIN_USERNAME!r}.")

    if ADMIN_PASSWORD == "admin123":
        print("WARNING: ADMIN_PASSWORD is still the default value.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
