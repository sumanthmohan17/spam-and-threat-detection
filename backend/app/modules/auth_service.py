"""
SQLite-backed User Authentication, Sign-Up Email Verification & Session Management Service.
Uses Python's built-in sqlite3 and PBKDF2-HMAC-SHA256 password hashing.
"""
import hashlib
import re
import secrets
import sqlite3
import time
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from backend.app.modules.otp_service import generate_otp_code, send_smtp_email

DEFAULT_DB_PATH = Path(__file__).resolve().parents[1] / "data" / "users.db"
PBKDF2_ITERATIONS = 200_000
SESSION_TTL_REMEMBER_SECONDS = 7 * 24 * 3600   # 7 days
SESSION_TTL_SHORT_SECONDS = 12 * 3600        # 12 hours
VERIFICATION_EXPIRY_SECONDS = 600            # 10 minutes
MAX_VERIFICATION_ATTEMPTS = 5
EMAIL_REGEX = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")

DISPOSABLE_EMAIL_DOMAINS = {
    "mailinator.com",
    "10minutemail.com",
    "10minutemail.net",
    "guerrillamail.com",
    "guerrillamailblock.com",
    "tempmail.com",
    "temp-mail.org",
    "yopmail.com",
    "trashmail.com",
    "throwawaymail.com",
    "getnada.com",
    "fakeinbox.com",
    "dispostable.com",
    "maildrop.cc",
    "sharklasers.com",
}


def _get_connection(db_path: Optional[Path] = None) -> sqlite3.Connection:
    target = Path(db_path) if db_path is not None else DEFAULT_DB_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(target), timeout=10.0)
    conn.row_factory = sqlite3.Row
    return conn


def init_auth_db(db_path: Optional[Path] = None) -> None:
    """Create users, pending_registrations, and sessions tables if missing."""
    with _get_connection(db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'Security Analyst',
                created_at REAL NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS pending_registrations (
                email TEXT PRIMARY KEY,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'Security Analyst',
                code_hash TEXT NOT NULL,
                remember_me INTEGER NOT NULL DEFAULT 1,
                attempts INTEGER NOT NULL DEFAULT 0,
                created_at REAL NOT NULL,
                expires_at REAL NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS sessions (
                token_hash TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                email TEXT NOT NULL,
                role TEXT NOT NULL,
                created_at REAL NOT NULL,
                expires_at REAL NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
            """
        )
        conn.commit()


def hash_password(password: str) -> str:
    """Hash a plaintext password using PBKDF2-HMAC-SHA256 with a random 16-byte salt."""
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), PBKDF2_ITERATIONS)
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Verify a plaintext password against a stored PBKDF2-HMAC-SHA256 hash."""
    try:
        algorithm, iter_str, salt, expected_hex = stored_hash.split("$", 3)
        if algorithm != "pbkdf2_sha256":
            return False
        iterations = int(iter_str)
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), iterations)
        return secrets.compare_digest(dk.hex(), expected_hex)
    except Exception:
        return False


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _create_session(
    conn: sqlite3.Connection,
    user_id: int,
    email: str,
    role: str,
    remember_me: bool = True,
) -> Tuple[str, int]:
    ttl = SESSION_TTL_REMEMBER_SECONDS if remember_me else SESSION_TTL_SHORT_SECONDS
    now = time.time()
    raw_token = f"def_sec_{secrets.token_urlsafe(32)}"
    token_hash = _hash_token(raw_token)
    conn.execute(
        """
        INSERT INTO sessions (token_hash, user_id, email, role, created_at, expires_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (token_hash, user_id, email, role, now, now + ttl),
    )
    return raw_token, ttl


def _is_disposable_email(email: str) -> bool:
    domain = email.rsplit("@", 1)[-1].lower().strip()
    return domain in DISPOSABLE_EMAIL_DOMAINS


def register_user(
    email: str,
    password: str,
    remember_me: bool = True,
    role: str = "Security Analyst",
    db_path: Optional[Path] = None,
) -> Tuple[bool, int, str, Optional[Dict[str, Any]]]:
    """
    Start sign-up by storing a pending registration and sending a 6-digit
    verification code via SMTP to prove email ownership.
    Returns (success, http_status, message, data).
    """
    clean_email = (email or "").strip().lower()
    if not clean_email or not EMAIL_REGEX.match(clean_email):
        return False, 400, "Please enter a valid email address.", None

    if _is_disposable_email(clean_email):
        return False, 400, "Disposable or temporary email addresses are not allowed. Please use a real email.", None

    if not password or len(password) < 6:
        return False, 400, "Password must be at least 6 characters long.", None

    init_auth_db(db_path)

    with _get_connection(db_path) as conn:
        existing = conn.execute("SELECT id FROM users WHERE email = ?", (clean_email,)).fetchone()
        if existing is not None:
            return False, 409, "An account with this email already exists. Please sign in.", None

    code = generate_otp_code()
    dispatched, info_message = send_smtp_email(clean_email, code)
    if not dispatched:
        return False, 503, info_message, None

    pwd_hash = hash_password(password)
    code_hash = _hash_token(f"{clean_email}:{code}")
    now = time.time()

    with _get_connection(db_path) as conn:
        conn.execute(
            """
            INSERT INTO pending_registrations
                (email, password_hash, role, code_hash, remember_me, attempts, created_at, expires_at)
            VALUES (?, ?, ?, ?, ?, 0, ?, ?)
            ON CONFLICT(email) DO UPDATE SET
                password_hash = excluded.password_hash,
                role = excluded.role,
                code_hash = excluded.code_hash,
                remember_me = excluded.remember_me,
                attempts = 0,
                created_at = excluded.created_at,
                expires_at = excluded.expires_at
            """,
            (clean_email, pwd_hash, role, code_hash, int(bool(remember_me)), now, now + VERIFICATION_EXPIRY_SECONDS),
        )
        conn.commit()

    return True, 202, f"Verification code sent to {clean_email}. Please check your inbox.", {
        "requires_verification": True,
        "auth_token": None,
        "email": clean_email,
        "role": role,
        "expires_in_seconds": VERIFICATION_EXPIRY_SECONDS,
    }


def verify_registration(
    email: str,
    code: str,
    db_path: Optional[Path] = None,
) -> Tuple[bool, int, str, Optional[Dict[str, Any]]]:
    """
    Verify the 6-digit email code for a pending sign-up, activate the user
    account in SQLite, and issue an authenticated session token.
    """
    clean_email = (email or "").strip().lower()
    clean_code = (code or "").strip()

    if not clean_email or not EMAIL_REGEX.match(clean_email):
        return False, 400, "Please enter a valid email address.", None
    if not clean_code or len(clean_code) != 6 or not clean_code.isdigit():
        return False, 400, "Please enter the 6-digit verification code.", None

    init_auth_db(db_path)
    now = time.time()

    with _get_connection(db_path) as conn:
        pending = conn.execute(
            "SELECT * FROM pending_registrations WHERE email = ?",
            (clean_email,),
        ).fetchone()

        if pending is None:
            return False, 404, "No pending sign-up found for this email. Please register again.", None

        if now > pending["expires_at"]:
            conn.execute("DELETE FROM pending_registrations WHERE email = ?", (clean_email,))
            conn.commit()
            return False, 400, "Verification code has expired. Please request a new code.", None

        if pending["attempts"] >= MAX_VERIFICATION_ATTEMPTS:
            conn.execute("DELETE FROM pending_registrations WHERE email = ?", (clean_email,))
            conn.commit()
            return False, 429, "Maximum verification attempts exceeded. Please register again.", None

        expected_hash = pending["code_hash"]
        provided_hash = _hash_token(f"{clean_email}:{clean_code}")

        if not secrets.compare_digest(provided_hash, expected_hash):
            new_attempts = pending["attempts"] + 1
            conn.execute(
                "UPDATE pending_registrations SET attempts = ? WHERE email = ?",
                (new_attempts, clean_email),
            )
            conn.commit()
            remaining = MAX_VERIFICATION_ATTEMPTS - new_attempts
            return False, 400, f"Invalid verification code. {remaining} attempt(s) remaining.", None

        # Code verified: guard against race where account was already activated
        existing = conn.execute("SELECT id FROM users WHERE email = ?", (clean_email,)).fetchone()
        if existing is not None:
            conn.execute("DELETE FROM pending_registrations WHERE email = ?", (clean_email,))
            conn.commit()
            return False, 409, "An account with this email already exists. Please sign in.", None

        cursor = conn.execute(
            "INSERT INTO users (email, password_hash, role, created_at) VALUES (?, ?, ?, ?)",
            (clean_email, pending["password_hash"], pending["role"], now),
        )
        user_id = cursor.lastrowid
        remember_me = bool(pending["remember_me"])
        token, ttl = _create_session(conn, user_id, clean_email, pending["role"], remember_me=remember_me)
        conn.execute("DELETE FROM pending_registrations WHERE email = ?", (clean_email,))
        conn.commit()

    return True, 201, "Email verified. Account created and signed in.", {
        "requires_verification": False,
        "auth_token": token,
        "email": clean_email,
        "role": pending["role"],
        "expires_in_seconds": ttl,
    }


def resend_registration_code(
    email: str,
    db_path: Optional[Path] = None,
) -> Tuple[bool, int, str, Optional[Dict[str, Any]]]:
    """Generate and resend a fresh 6-digit verification code for a pending sign-up."""
    clean_email = (email or "").strip().lower()
    if not clean_email or not EMAIL_REGEX.match(clean_email):
        return False, 400, "Please enter a valid email address.", None

    init_auth_db(db_path)

    with _get_connection(db_path) as conn:
        pending = conn.execute(
            "SELECT email FROM pending_registrations WHERE email = ?",
            (clean_email,),
        ).fetchone()
        if pending is None:
            return False, 404, "No pending sign-up found for this email. Please register again.", None

    code = generate_otp_code()
    dispatched, info_message = send_smtp_email(clean_email, code)
    if not dispatched:
        return False, 503, info_message, None

    now = time.time()
    code_hash = _hash_token(f"{clean_email}:{code}")
    with _get_connection(db_path) as conn:
        conn.execute(
            """
            UPDATE pending_registrations
            SET code_hash = ?, attempts = 0, created_at = ?, expires_at = ?
            WHERE email = ?
            """,
            (code_hash, now, now + VERIFICATION_EXPIRY_SECONDS, clean_email),
        )
        conn.commit()

    return True, 200, f"A new verification code has been sent to {clean_email}.", {
        "requires_verification": True,
        "email": clean_email,
        "expires_in_seconds": VERIFICATION_EXPIRY_SECONDS,
    }


def authenticate_user(
    email: str,
    password: str,
    remember_me: bool = True,
    db_path: Optional[Path] = None,
) -> Tuple[bool, int, str, Optional[Dict[str, Any]]]:
    """
    Verify email + password against SQLite and issue a session token.
    Returns (success, http_status, message, session_data).
    """
    clean_email = (email or "").strip().lower()
    if not clean_email or not EMAIL_REGEX.match(clean_email):
        return False, 400, "Please enter a valid email address.", None

    if not password:
        return False, 400, "Password is required.", None

    init_auth_db(db_path)

    with _get_connection(db_path) as conn:
        user = conn.execute(
            "SELECT id, email, password_hash, role FROM users WHERE email = ?",
            (clean_email,),
        ).fetchone()

        if user is None or not verify_password(password, user["password_hash"]):
            return False, 401, "Invalid email or password.", None

        # Opportunistically clean up expired sessions for this user
        now = time.time()
        conn.execute("DELETE FROM sessions WHERE user_id = ? AND expires_at <= ?", (user["id"], now))

        token, ttl = _create_session(
            conn,
            user["id"],
            user["email"],
            user["role"],
            remember_me=remember_me,
        )
        conn.commit()

    return True, 200, "Sign in successful.", {
        "auth_token": token,
        "email": user["email"],
        "role": user["role"],
        "expires_in_seconds": ttl,
    }


def get_user_by_token(token: Optional[str], db_path: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    """Return user session info if token exists in SQLite and is not expired."""
    if not token or not isinstance(token, str):
        return None

    clean_token = token.strip()
    if not clean_token:
        return None

    init_auth_db(db_path)
    token_hash = _hash_token(clean_token)
    now = time.time()

    with _get_connection(db_path) as conn:
        row = conn.execute(
            """
            SELECT u.id AS user_id, s.email, s.role, u.created_at, s.expires_at
            FROM sessions s
            JOIN users u ON s.user_id = u.id
            WHERE s.token_hash = ?
            """,
            (token_hash,),
        ).fetchone()

        if row is None:
            return None

        if row["expires_at"] <= now:
            conn.execute("DELETE FROM sessions WHERE token_hash = ?", (token_hash,))
            conn.commit()
            return None

        return {
            "user_id": row["user_id"],
            "email": row["email"],
            "role": row["role"],
            "created_at": row["created_at"],
            "expires_at": row["expires_at"],
        }


def revoke_session_token(token: Optional[str], db_path: Optional[Path] = None) -> bool:
    """Revoke a session token in SQLite."""
    if not token or not isinstance(token, str):
        return False
    clean_token = token.strip()
    if not clean_token:
        return False

    init_auth_db(db_path)
    token_hash = _hash_token(clean_token)
    with _get_connection(db_path) as conn:
        cursor = conn.execute("DELETE FROM sessions WHERE token_hash = ?", (token_hash,))
        conn.commit()
        return cursor.rowcount > 0
