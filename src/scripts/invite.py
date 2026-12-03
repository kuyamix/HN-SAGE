# src/scripts/invite.py
"""
Manage registration invites.

    python -m src.scripts.invite --count 3
    python -m src.scripts.invite --list
    python -m src.scripts.invite --revoke <token>
"""
import argparse
import secrets
import time
from datetime import datetime, timezone

from src.config import PUBLIC_BASE_URL
from src.db import get_db, migrate


def _fmt(ts: int | None) -> str:
    if not ts:
        return "-"
    return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")


def mint(count: int, created_by: str) -> list[str]:
    migrate()
    tokens = []
    with get_db() as conn:
        for _ in range(count):
            token = secrets.token_urlsafe(16)  # 22 chars, URL-safe
            conn.execute(
                "INSERT INTO invites (token, created_by, created_at) VALUES (?, ?, ?)",
                (token, created_by, int(time.time())),
            )
            tokens.append(token)
        conn.commit()
    return tokens


def list_invites():
    migrate()
    with get_db() as conn:
        return conn.execute(
            """
            SELECT token, created_by, created_at, used_at, used_by
            FROM invites
            ORDER BY created_at DESC
            """
        ).fetchall()


def revoke(token: str) -> int:
    migrate()
    with get_db() as conn:
        cur = conn.execute(
            "DELETE FROM invites WHERE token = ? AND used_at IS NULL", (token,)
        )
        conn.commit()
        return cur.rowcount


def main():
    parser = argparse.ArgumentParser(description="Manage HN-Sage registration invites")
    parser.add_argument("--count", type=int, help="Mint N new invite tokens")
    parser.add_argument("--by", default="admin", help="Who is minting (recorded)")
    parser.add_argument("--list", action="store_true", help="List all invites")
    parser.add_argument("--revoke", metavar="TOKEN", help="Delete an unused invite")
    args = parser.parse_args()

    if args.count:
        tokens = mint(args.count, args.by)
        print(f"Created {len(tokens)} invite link(s):\n")
        for t in tokens:
            print(f"  {PUBLIC_BASE_URL}/register?invite={t}")
        print("\nEach link works exactly once.")

    elif args.revoke:
        n = revoke(args.revoke)
        print("Revoked." if n else "No unused invite matched that token.")

    elif args.list:
        rows = list_invites()
        if not rows:
            print("No invites yet. Mint some with --count N")
            return
        print(f"{'TOKEN':<24} {'STATUS':<10} {'CREATED':<18} {'USED BY':<16} BY")
        print("-" * 90)
        for r in rows:
            status = "unused" if r["used_at"] is None else "used"
            print(
                f"{r['token']:<24} {status:<10} {_fmt(r['created_at']):<18} "
                f"{(r['used_by'] or '-'):<16} {r['created_by'] or '-'}"
            )

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
