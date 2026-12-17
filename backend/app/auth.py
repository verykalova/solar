import hashlib
import hmac
import os
import secrets
import time

from fastapi import Cookie, Depends, HTTPException, Request

from .db import get_db

SESSION_TTL = 7 * 24 * 3600
COOKIE_NAME = "session"
COOKIE_SECURE = os.environ.get("COOKIE_SECURE", "0") == "1"

def use_scrypt(password: str, salt: bytes) -> str:
    return hashlib.scrypt(password.encode(), salt=salt, n=2 ** 14, r=8, p=1).hex()


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    return f"{salt.hex()}${use_scrypt(password, salt)}"

def verify_password(password: str, stored: str) -> bool:
    salt_hex, digest = stored.split("$")
    return hmac.compare_digest(use_scrypt(password, bytes.fromhex(salt_hex)), digest)

def token_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()

def create_session(db, user_id: int) -> tuple[str, str]:
    token = secrets.token_urlsafe(32)
    csrf = secrets.token_urlsafe(32)
    db.execute(
        "INSERT INTO sessions (token_hash, user_id, csrf_token, expires_at) VALUES (?,?,?,?)",
        (token_hash(token), user_id, csrf, int(time.time()) + SESSION_TTL),
    )
    db.commit()
    return token, csrf

def delete_session(db, token: str) -> None:
    db.execute("DELETE FROM sessions WHERE token_hash = ?", (token_hash(token),))
    db.commit()

def current_user(
    request: Request,
    db=Depends(get_db),
    session: str | None = Cookie(default=None, alias=COOKIE_NAME),
) -> dict:
    """ authenticeert session cookie en voor state-veranderende methodes de CSRF header.."""
    if not session:
        raise HTTPException(401, "Not logged in")
    row = db.execute(
        """SELECT u.id, u.email, s.csrf_token FROM sessions s JOIN users u ON u.id = s.user_id
           WHERE s.token_hash = ? AND s.expires_at > ?""",
        (token_hash(session), int(time.time())),
    ).fetchone()
    if not row:
        raise HTTPException(401, "Not logged in")
    if request.method not in ("GET", "HEAD", "OPTIONS"):
        sent = request.headers.get("x-csrf-token", "")
        if not hmac.compare_digest(sent, row["csrf_token"]):
            raise HTTPException(403, "Missing or invalid CSRF token")
    return {"id": row["id"], "email": row["email"], "csrfToken": row["csrf_token"]}
