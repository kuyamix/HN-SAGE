# src/core/mailer.py
"""Minimal SMTP delivery for invite emails. Degrades to a no-op when unconfigured."""
import logging
import smtplib
from email.message import EmailMessage

from src.config import (
    SMTP_FROM,
    SMTP_HOST,
    SMTP_PASSWORD,
    SMTP_PORT,
    SMTP_USE_TLS,
    SMTP_USER,
)

log = logging.getLogger("core.mailer")


def smtp_configured() -> bool:
    return bool(SMTP_HOST and SMTP_USER and SMTP_PASSWORD)


def send_invite_email(to_email: str, invite_url: str) -> bool:
    """Send an invite link. Returns True only if delivery succeeded."""
    if not smtp_configured():
        log.info("SMTP not configured; skipping email to %s", to_email)
        return False

    msg = EmailMessage()
    msg["Subject"] = "Your HN-Sage invitation"
    msg["From"] = SMTP_FROM or SMTP_USER
    msg["To"] = to_email
    msg.set_content(
        "You have been approved for access to HN-Sage.\n\n"
        f"Create your account here:\n{invite_url}\n\n"
        "This link works once, and must be used with this email address.\n"
        "If you did not request access, you can ignore this message."
    )

    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=15) as server:
            if SMTP_USE_TLS:
                server.starttls()
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.send_message(msg)
        log.info("Invite email sent to %s", to_email)
        return True
    except Exception as e:
        log.warning("Failed to send invite email to %s: %s", to_email, e)
        return False
