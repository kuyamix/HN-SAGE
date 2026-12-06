# src/api/admin.py
import logging
import secrets
import time
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from src.api.auth import current_user, require_admin
from src.config import INGEST_LIMIT, PUBLIC_BASE_URL
from src.core import mailer
from src.core.retrieval import init_retrieval
from src.db import get_db

router = APIRouter()
log = logging.getLogger("api.admin")

STATIC_DIR = Path(__file__).resolve().parent.parent.parent / "static"
templates = Jinja2Templates(directory=STATIC_DIR)

# 300 HN stories maps onto roughly 42 Lobsters stories, mirroring the ratio the
# retrieval evaluation was run against.
LOBSTERS_RATIO = 7


# ---------------------------------------------------------------- page

@router.get("/admin", response_class=HTMLResponse)
async def admin_page(request: Request):
    username = current_user(request)
    if not username:
        return RedirectResponse(url="/login", status_code=303)

    with get_db() as conn:
        row = conn.execute(
            "SELECT role FROM users WHERE username = ?", (username,)
        ).fetchone()

    if not row or row["role"] != "admin":
        return RedirectResponse(url="/", status_code=303)

    return templates.TemplateResponse(
        request, "admin.html", {"request": request, "username": username}
    )


# ---------------------------------------------------------------- session info

@router.get("/api/me")
def me(request: Request):
    username = current_user(request)
    if not username:
        raise HTTPException(status_code=401, detail="Not authenticated")

    with get_db() as conn:
        row = conn.execute(
            "SELECT role FROM users WHERE username = ?", (username,)
        ).fetchone()

    return {"username": username, "role": row["role"] if row else "member"}


# ---------------------------------------------------------------- overview

@router.get("/api/admin/overview")
def overview(_: str = Depends(require_admin)):
    with get_db() as conn:
        stories = conn.execute("SELECT COUNT(*) FROM stories").fetchone()[0]
        chunks = conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
        users = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        unused = conn.execute(
            "SELECT COUNT(*) FROM invites WHERE used_at IS NULL"
        ).fetchone()[0]
        used = conn.execute(
            "SELECT COUNT(*) FROM invites WHERE used_at IS NOT NULL"
        ).fetchone()[0]
        pending = conn.execute(
            "SELECT COUNT(*) FROM invite_requests WHERE status = 'pending'"
        ).fetchone()[0]
        ai_calls = conn.execute(
            "SELECT COUNT(*) FROM usage_events "
            "WHERE created_at >= CAST(strftime('%s','now','-1 day') AS INTEGER)"
        ).fetchone()[0]
        per_source = conn.execute(
            "SELECT source_id, COUNT(*) AS c FROM stories GROUP BY source_id"
        ).fetchall()

    return {
        "stories": stories,
        "chunks": chunks,
        "users": users,
        "invites_unused": unused,
        "invites_used": used,
        "requests_pending": pending,
        "ai_calls_24h": ai_calls,
        "per_source": {r["source_id"]: r["c"] for r in per_source},
    }


# ---------------------------------------------------------------- users

@router.get("/api/admin/users")
def list_users(_: str = Depends(require_admin)):
    with get_db() as conn:
        rows = conn.execute(
            "SELECT username, role, created_at FROM users ORDER BY created_at ASC"
        ).fetchall()
    return [dict(r) for r in rows]


@router.patch("/api/admin/users/{username}")
def set_role(username: str, role: str, admin: str = Depends(require_admin)):
    if role not in ("admin", "member"):
        raise HTTPException(status_code=400, detail="Role must be 'admin' or 'member'")

    with get_db() as conn:
        target = conn.execute(
            "SELECT role FROM users WHERE username = ?", (username,)
        ).fetchone()
        if not target:
            raise HTTPException(status_code=404, detail="User not found")

        if target["role"] == "admin" and role != "admin":
            admins = conn.execute(
                "SELECT COUNT(*) FROM users WHERE role = 'admin'"
            ).fetchone()[0]
            if admins <= 1:
                raise HTTPException(
                    status_code=400, detail="Cannot remove the last administrator"
                )

        conn.execute("UPDATE users SET role = ? WHERE username = ?", (role, username))

    return {"ok": True}


@router.delete("/api/admin/users/{username}")
def delete_user(username: str, admin: str = Depends(require_admin)):
    if username == admin:
        raise HTTPException(status_code=400, detail="You cannot delete your own account")

    with get_db() as conn:
        target = conn.execute(
            "SELECT role FROM users WHERE username = ?", (username,)
        ).fetchone()
        if not target:
            raise HTTPException(status_code=404, detail="User not found")

        if target["role"] == "admin":
            admins = conn.execute(
                "SELECT COUNT(*) FROM users WHERE role = 'admin'"
            ).fetchone()[0]
            if admins <= 1:
                raise HTTPException(
                    status_code=400, detail="Cannot delete the last administrator"
                )

        conn.execute("DELETE FROM users WHERE username = ?", (username,))

    return {"ok": True}


# ---------------------------------------------------------------- access requests

@router.get("/api/admin/requests")
def list_requests(_: str = Depends(require_admin)):
    with get_db() as conn:
        rows = conn.execute(
            """
            SELECT id, email, status, created_at, decided_at, decided_by, invite_token
            FROM invite_requests
            ORDER BY
                CASE status WHEN 'pending' THEN 0 ELSE 1 END,
                created_at DESC
            """
        ).fetchall()

    return [dict(r) for r in rows]


@router.post("/api/admin/requests/{req_id}/approve")
def approve_request(req_id: int, admin: str = Depends(require_admin)):
    with get_db() as conn:
        req = conn.execute(
            "SELECT * FROM invite_requests WHERE id = ?", (req_id,)
        ).fetchone()

        if not req:
            raise HTTPException(status_code=404, detail="Request not found")
        if req["status"] != "pending":
            raise HTTPException(status_code=400, detail="Request already decided")

        token = secrets.token_urlsafe(16)
        conn.execute(
            "INSERT INTO invites (token, created_by, created_at, email) VALUES (?, ?, ?, ?)",
            (token, admin, int(time.time()), req["email"]),
        )
        conn.execute(
            "UPDATE invite_requests SET status = 'approved', decided_at = ?, "
            "decided_by = ?, invite_token = ? WHERE id = ?",
            (int(time.time()), admin, token, req_id),
        )

    url = f"{PUBLIC_BASE_URL}/register?invite={token}"
    sent = mailer.send_invite_email(req["email"], url) if mailer.smtp_configured() else False

    return {"ok": True, "url": url, "email_sent": sent, "email": req["email"]}


@router.post("/api/admin/requests/{req_id}/reject")
def reject_request(req_id: int, admin: str = Depends(require_admin)):
    with get_db() as conn:
        req = conn.execute(
            "SELECT status FROM invite_requests WHERE id = ?", (req_id,)
        ).fetchone()

        if not req:
            raise HTTPException(status_code=404, detail="Request not found")
        if req["status"] != "pending":
            raise HTTPException(status_code=400, detail="Request already decided")

        conn.execute(
            "UPDATE invite_requests SET status = 'rejected', decided_at = ?, "
            "decided_by = ? WHERE id = ?",
            (int(time.time()), admin, req_id),
        )

    return {"ok": True}


# ---------------------------------------------------------------- invites

@router.get("/api/admin/invites")
def list_invites(_: str = Depends(require_admin)):
    with get_db() as conn:
        rows = conn.execute(
            """
            SELECT token, email, created_by, created_at, used_at, used_by
            FROM invites ORDER BY created_at DESC
            """
        ).fetchall()

    return [
        {
            "token": r["token"],
            "email": r["email"],
            "url": f"{PUBLIC_BASE_URL}/register?invite={r['token']}",
            "created_by": r["created_by"],
            "created_at": r["created_at"],
            "used_at": r["used_at"],
            "used_by": r["used_by"],
        }
        for r in rows
    ]


@router.post("/api/admin/invites")
def mint_invites(count: int = 1, admin: str = Depends(require_admin)):
    count = max(1, min(count, 20))
    tokens = []

    with get_db() as conn:
        for _ in range(count):
            token = secrets.token_urlsafe(16)
            conn.execute(
                "INSERT INTO invites (token, created_by, created_at) VALUES (?, ?, ?)",
                (token, admin, int(time.time())),
            )
            tokens.append(token)

    return {
        "ok": True,
        "invites": [
            {"token": t, "url": f"{PUBLIC_BASE_URL}/register?invite={t}"} for t in tokens
        ],
    }


@router.delete("/api/admin/invites/{token}")
def revoke_invite(token: str, _: str = Depends(require_admin)):
    with get_db() as conn:
        cur = conn.execute(
            "DELETE FROM invites WHERE token = ? AND used_at IS NULL", (token,)
        )

    if cur.rowcount == 0:
        raise HTTPException(status_code=404, detail="Invite not found or already used")
    return {"ok": True}


# ---------------------------------------------------------------- usage analytics

@router.get("/api/admin/usage")
def usage_stats(days: int = 7, _: str = Depends(require_admin)):
    days = max(1, min(days, 90))
    since = int(time.time()) - days * 86400

    with get_db() as conn:
        per_user = conn.execute(
            """
            SELECT username,
                   SUM(CASE WHEN endpoint = 'ask' THEN 1 ELSE 0 END) AS ask_calls,
                   SUM(CASE WHEN endpoint = 'summarize' THEN 1 ELSE 0 END) AS summarize_calls,
                   COUNT(*) AS total
            FROM usage_events
            WHERE created_at >= ?
            GROUP BY username
            ORDER BY total DESC
            """,
            (since,),
        ).fetchall()

        per_day = conn.execute(
            """
            SELECT date(created_at, 'unixepoch') AS day, COUNT(*) AS count
            FROM usage_events
            WHERE created_at >= ?
            GROUP BY day
            ORDER BY day ASC
            """,
            (since,),
        ).fetchall()

        total = conn.execute(
            "SELECT COUNT(*) FROM usage_events WHERE created_at >= ?", (since,)
        ).fetchone()[0]

    return {
        "window_days": days,
        "total": total,
        "per_user": [dict(r) for r in per_user],
        "per_day": [dict(r) for r in per_day],
    }


# ---------------------------------------------------------------- maintenance

@router.post("/api/admin/ingest")
def trigger_ingest(background: BackgroundTasks, _: str = Depends(require_admin)):
    from src.ingest.sources.hackernews import run_hn_ingest
    from src.ingest.sources.lobsters import run_lobsters_ingest

    def job():
        lobsters_limit = max(INGEST_LIMIT // LOBSTERS_RATIO, 5)
        try:
            log.info(
                "Manual ingestion started: %d HN, %d Lobsters.",
                INGEST_LIMIT, lobsters_limit,
            )
            hn = run_hn_ingest(INGEST_LIMIT)
            lob = run_lobsters_ingest(lobsters_limit)
            log.info("Manual ingestion fetched %d HN and %d Lobsters stories.", hn, lob)
            init_retrieval()
            log.info("Retrieval index reloaded after manual ingestion.")
        except Exception:
            log.exception("Manual ingestion failed")

    background.add_task(job)
    return {
        "ok": True,
        "message": (
            f"Ingestion started in the background ({INGEST_LIMIT} HN, "
            f"{max(INGEST_LIMIT // LOBSTERS_RATIO, 5)} Lobsters). "
            "This takes several minutes."
        ),
    }


@router.post("/api/admin/etl")
def trigger_etl(background: BackgroundTasks, _: str = Depends(require_admin)):
    from src.scripts.etl import run_etl

    def job():
        try:
            run_etl()
        except Exception:
            log.exception("ETL failed")

    background.add_task(job)
    return {"ok": True, "message": "ETL started in the background."}
