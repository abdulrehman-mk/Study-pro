"""Token hashing, rate limits, failed sign-ins, emailed codes and password resets."""

import hashlib
import math
import secrets
from datetime import UTC, datetime, timedelta

from psycopg2.extras import Json
from werkzeug.security import check_password_hash, generate_password_hash

from db.connection import get_db_connection

# One-time email codes (sign-up verification and password reset)
EMAIL_CODE_TTL = timedelta(minutes=10)
EMAIL_CODE_MAX_ATTEMPTS = 5
EMAIL_CODE_RESEND_SECONDS = 60
CODE_PROBLEM_EXPIRED = "This code is invalid or has expired. Request a new one."
CODE_PROBLEM_LOCKED = "Too many incorrect attempts. Request a new code."


# --- Token hashing and rate limits ---


def hash_token(raw_token: str) -> str:
    """Compute SHA-256 hex digest of a raw reset token."""
    return hashlib.sha256(raw_token.strip().encode("utf-8")).hexdigest()


def hash_identifier(value: str) -> str:
    """Compute SHA-256 hex digest of a normalized identifier (email or IP)."""
    return hashlib.sha256(value.strip().lower().encode("utf-8")).hexdigest()


def record_and_check_rate_limit(action: str, email: str, ip_address: str, email_limit: int, ip_limit: int):
    """
    Persistent, concurrency-safe rolling one-hour limit for an action
    ("signup", "reset" or "videos"), counted separately per email address and per IP.
    Records the request when it is allowed.
    Returns (allowed: bool, retry_after_minutes: int, message: str).
    """
    email_hash = hash_identifier(f"{action}:{email}")
    ip_hash = hash_identifier(f"{action}:{ip_address}")
    checks = (("email", email_hash, email_limit, "this email address"), ("ip", ip_hash, ip_limit, "your network"))

    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            # Serialize concurrent requests for the same email or IP
            for kind, digest, _, _ in checks:
                cur.execute("SELECT pg_advisory_xact_lock(hashtext(%s));", (f"rl_{kind}_{digest[:30]}",))

            # Keep the table small: nothing older than a day is ever needed
            cur.execute("DELETE FROM auth_rate_limits WHERE requested_at < NOW() - INTERVAL '24 hours';")

            now_utc = datetime.now(UTC)
            for kind, digest, limit, label in checks:
                cur.execute(
                    """
                    SELECT COUNT(*) AS count, MIN(requested_at) AS oldest
                    FROM auth_rate_limits
                    WHERE identifier_type = %s AND identifier_hash = %s
                      AND requested_at >= NOW() - INTERVAL '1 hour';
                    """,
                    (kind, digest),
                )
                row = cur.fetchone()
                if row["count"] >= limit:
                    remaining = 3600 - (now_utc - row["oldest"]).total_seconds()
                    retry_after = max(1, math.ceil(remaining / 60))
                    conn.rollback()
                    return False, retry_after, f"Too many requests from {label}. Try again in {retry_after} minute(s)."

            cur.execute(
                """
                INSERT INTO auth_rate_limits (identifier_type, identifier_hash)
                VALUES ('email', %s), ('ip', %s);
                """,
                (email_hash, ip_hash),
            )
        conn.commit()
        return True, 0, "OK"
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


# --- Failed sign-in limits (NFR-11) ---


def recent_login_failures(email: str, ip_address: str, window_minutes: int):
    """
    Failed sign-ins in the last ``window_minutes``, per email address and per
    IP address, with the oldest of each so a wait time can be given.
    """
    conn = get_db_connection(autocommit=True)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT identifier_type, COUNT(*) AS count, MIN(requested_at) AS oldest
                FROM auth_rate_limits
                WHERE ((identifier_type = 'email' AND identifier_hash = %s)
                    OR (identifier_type = 'ip' AND identifier_hash = %s))
                  AND requested_at >= NOW() - make_interval(mins => %s)
                GROUP BY identifier_type;
                """,
                (hash_identifier(f"login:{email}"), hash_identifier(f"login:{ip_address}"), window_minutes),
            )
            return {r["identifier_type"]: r for r in cur.fetchall()}
    finally:
        conn.close()


def record_login_failure(email: str, ip_address: str):
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO auth_rate_limits (identifier_type, identifier_hash) VALUES ('email', %s), ('ip', %s);",
                (hash_identifier(f"login:{email}"), hash_identifier(f"login:{ip_address}")),
            )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def clear_login_failures(email: str):
    """A successful sign-in forgives the account's earlier mistakes (not the IP's)."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "DELETE FROM auth_rate_limits WHERE identifier_type = 'email' AND identifier_hash = %s;",
                (hash_identifier(f"login:{email}"),),
            )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


# --- One-time email codes ---


def issue_email_code(purpose: str, email: str, payload: dict = None, resend: bool = False):
    """
    Create or replace the code for (purpose, email) and return it in plain text
    so it can be emailed; only its hash is stored.

    ``payload`` holds a pending sign-up's details. A resend keeps the stored
    payload and needs a pending request to exist.
    Returns (code, payload, wait_seconds). ``code`` is None when the previous
    code was sent less than EMAIL_CODE_RESEND_SECONDS ago (``wait_seconds`` > 0)
    or when a resend finds nothing pending (``wait_seconds`` == 0).
    """
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM email_codes WHERE expires_at < NOW() - INTERVAL '1 day';")
            cur.execute(
                "SELECT payload, sent_at FROM email_codes WHERE purpose = %s AND email = %s FOR UPDATE;",
                (purpose, email),
            )
            existing = cur.fetchone()
            if resend and existing is None:
                conn.commit()
                return None, None, 0
            if existing:
                waited = (datetime.now(UTC) - existing["sent_at"]).total_seconds()
                if waited < EMAIL_CODE_RESEND_SECONDS:
                    conn.commit()
                    return None, existing["payload"], math.ceil(EMAIL_CODE_RESEND_SECONDS - waited)

            code = f"{secrets.randbelow(10**6):06d}"
            cur.execute(
                """
                INSERT INTO email_codes (purpose, email, code_hash, payload, expires_at)
                VALUES (%s, %s, %s, %s, NOW() + %s)
                ON CONFLICT (purpose, email) DO UPDATE
                SET code_hash = EXCLUDED.code_hash,
                    payload = COALESCE(EXCLUDED.payload, email_codes.payload),
                    attempts = 0,
                    sent_at = NOW(),
                    expires_at = EXCLUDED.expires_at
                RETURNING payload;
                """,
                (purpose, email, generate_password_hash(code), Json(payload) if payload else None, EMAIL_CODE_TTL),
            )
            stored_payload = cur.fetchone()["payload"]
        conn.commit()
        return code, stored_payload, 0
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def discard_email_code(purpose: str, email: str):
    """Forget a code that could not be delivered, so the student can retry at once."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM email_codes WHERE purpose = %s AND email = %s;", (purpose, email))
        conn.commit()
    finally:
        conn.close()


def _take_email_code(cur, purpose, email, code):
    """
    Check a submitted code inside the caller's transaction, locking its row.
    Returns (row, problem). On success the row is deleted, so a code works once.
    A wrong guess is counted; the caller must commit for the count to stick.
    """
    cur.execute(
        """
        SELECT id, code_hash, payload, attempts, expires_at
        FROM email_codes WHERE purpose = %s AND email = %s FOR UPDATE;
        """,
        (purpose, email),
    )
    row = cur.fetchone()
    if row is None or row["expires_at"] <= datetime.now(UTC):
        return None, CODE_PROBLEM_EXPIRED
    if row["attempts"] >= EMAIL_CODE_MAX_ATTEMPTS:
        return None, CODE_PROBLEM_LOCKED
    if not check_password_hash(row["code_hash"], code):
        cur.execute("UPDATE email_codes SET attempts = attempts + 1 WHERE id = %s;", (row["id"],))
        left = EMAIL_CODE_MAX_ATTEMPTS - row["attempts"] - 1
        if left == 0:
            return None, CODE_PROBLEM_LOCKED
        return None, f"Incorrect code. {left} attempt{'s' if left > 1 else ''} left."
    cur.execute("DELETE FROM email_codes WHERE id = %s;", (row["id"],))
    return row, None


def complete_signup(email: str, code: str):
    """
    Verify a sign-up code and create the account in one transaction.
    Returns (student, problem, conflict): ``conflict`` is True when the email
    was registered by someone else while the code was pending.
    """
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            pending, problem = _take_email_code(cur, "signup", email, code)
            if problem:
                conn.commit()  # keep the attempt count
                return None, problem, False

            cur.execute("SELECT 1 FROM students WHERE email = %s;", (email,))
            if cur.fetchone():
                conn.commit()  # the pending sign-up is void either way
                return None, "An account with this email address already exists. Please sign in.", True

            details = pending["payload"]
            cur.execute(
                """
                INSERT INTO students (full_name, email, password_hash, academic_program)
                VALUES (%s, %s, %s, %s)
                RETURNING id, full_name, email, academic_program, role, created_at;
                """,
                (details["full_name"], email, details["password_hash"], details["academic_program"]),
            )
            student = cur.fetchone()
        conn.commit()
        return student, None, False
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def start_password_reset(email: str, code: str, token_hash: str, expires_at: datetime):
    """
    Exchange a correct reset code for a single-use reset token (stored hashed).
    Returns ``problem``: None on success, otherwise a message for the student.
    """
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            _, problem = _take_email_code(cur, "reset", email, code)
            if problem:
                conn.commit()  # keep the attempt count
                return problem

            cur.execute("SELECT id FROM students WHERE email = %s;", (email,))
            student = cur.fetchone()
            if student is None:  # account deleted while the code was pending
                conn.commit()
                return CODE_PROBLEM_EXPIRED

            cur.execute(
                "INSERT INTO password_reset_tokens (student_id, token_hash, expires_at) VALUES (%s, %s, %s);",
                (student["id"], token_hash, expires_at),
            )
        conn.commit()
        return None
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def get_valid_reset_token(token_hash: str):
    """
    Validate a password reset token hash.
    Checks:
      1. Token exists in database
      2. Token has not already been used
      3. Token has not expired (within 15 minutes)
    Returns: (token_record, error_message)
    """
    conn = get_db_connection(autocommit=True)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT t.id, t.student_id, t.token_hash, t.expires_at, t.used, t.used_at,
                       s.email, s.full_name
                FROM password_reset_tokens t
                JOIN students s ON t.student_id = s.id
                WHERE t.token_hash = %s;
                """,
                (token_hash.strip(),),
            )
            token_record = cur.fetchone()

        if not token_record:
            return None, "Invalid password reset token."

        if token_record["used"]:
            return None, "This password reset token has already been used. Please request a new one."

        now_utc = datetime.now(UTC)
        if token_record["expires_at"] <= now_utc:
            return None, "This password reset token has expired. Please request a new one."

        return token_record, None
    finally:
        conn.close()


def complete_password_reset(token_hash: str, new_password_hash: str):
    """
    Atomically reset the student's password:
      - Validates and row-locks the token record
      - Updates student's password_hash
      - Marks the reset token as used with timestamp
      - Invalidates all other outstanding reset tokens for this student
      - Invalidates all active login sessions for this student
    Returns: (success: bool, message: str)
    """
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, student_id, expires_at, used
                FROM password_reset_tokens
                WHERE token_hash = %s
                FOR UPDATE;
                """,
                (token_hash.strip(),),
            )
            token_record = cur.fetchone()

            if not token_record:
                conn.rollback()
                return False, "Invalid password reset token."

            if token_record["used"]:
                conn.rollback()
                return False, "This password reset token has already been used. Please request a new one."

            now_utc = datetime.now(UTC)
            if token_record["expires_at"] <= now_utc:
                conn.rollback()
                return False, "This password reset token has expired. Please request a new one."

            student_id = token_record["student_id"]
            token_id = token_record["id"]

            # 1. Update student password
            cur.execute("UPDATE students SET password_hash = %s WHERE id = %s;", (new_password_hash, student_id))

            # 2. Mark current token as used
            cur.execute("UPDATE password_reset_tokens SET used = TRUE, used_at = NOW() WHERE id = %s;", (token_id,))

            # 3. Invalidate all other outstanding reset tokens for this student
            cur.execute(
                """
                UPDATE password_reset_tokens
                SET used = TRUE, used_at = NOW()
                WHERE student_id = %s AND id != %s AND used = FALSE;
                """,
                (student_id, token_id),
            )

            # 4. Invalidate all existing login sessions for security
            cur.execute("DELETE FROM student_sessions WHERE student_id = %s;", (student_id,))

        conn.commit()
        return True, "Your password has been successfully reset. Please sign in with your new password."
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
