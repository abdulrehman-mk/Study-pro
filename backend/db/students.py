"""Student accounts, profiles, study hours and sign-in sessions."""

import secrets
from datetime import UTC, datetime, timedelta

from db.connection import get_db_connection
from db.security import hash_token


def find_student_by_email(email):
    """Find a student by email address (case-insensitive) using parameterized query."""
    conn = get_db_connection(autocommit=True)
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, full_name, email, password_hash, academic_program, role, created_at "
                "FROM students WHERE LOWER(email) = LOWER(%s);",
                (email.strip(),),
            )
            return cur.fetchone()
    finally:
        conn.close()


def update_student_profile(student_id, full_name, academic_program):
    """Change a student's name and program; returns the updated student."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE students SET full_name = %s, academic_program = %s
                WHERE id = %s
                RETURNING id, full_name, email, academic_program, role, created_at;
                """,
                (full_name, academic_program, student_id),
            )
            student = cur.fetchone()
        conn.commit()
        return student
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def set_student_role(email, role):
    """Give an account the student or admin role; returns False if no account uses the email."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE students SET role = %s WHERE LOWER(email) = LOWER(%s) RETURNING id;", (role, email.strip())
            )
            updated = cur.fetchone() is not None
        conn.commit()
        return updated
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def get_study_hours(student_id):
    """Hours for each weekday, Monday first; None for a day not set yet."""
    conn = get_db_connection(autocommit=True)
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT weekday, hours FROM study_hours WHERE student_id = %s;", (student_id,))
            rows = cur.fetchall()
    finally:
        conn.close()
    week = [None] * 7
    for r in rows:
        week[r["weekday"]] = float(r["hours"])
    return week


def set_study_hours(student_id, week):
    """Replace all seven days at once, so a week is never half saved."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.executemany(
                """
                INSERT INTO study_hours (student_id, weekday, hours)
                VALUES (%s, %s, %s)
                ON CONFLICT (student_id, weekday) DO UPDATE SET hours = EXCLUDED.hours;
                """,
                [(student_id, day, hours) for day, hours in enumerate(week)],
            )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def get_system_counts():
    """Totals across all accounts, for the admin system page."""
    conn = get_db_connection(autocommit=True)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    (SELECT COUNT(*) FROM students) AS students,
                    (SELECT COUNT(*) FROM students WHERE role = 'admin') AS admins,
                    (SELECT COUNT(*) FROM courses) AS courses,
                    (SELECT COUNT(*) FROM topics) AS topics,
                    (SELECT COUNT(*) FROM student_sessions WHERE expires_at > NOW()) AS active_sessions;
                """
            )
            return cur.fetchone()
    finally:
        conn.close()


def create_session(student_id, days_valid=7):
    """Generate a random session token; only its hash is stored."""
    token = secrets.token_hex(32)
    expires_at = datetime.now(UTC) + timedelta(days=days_valid)

    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO student_sessions (token_hash, student_id, expires_at)
                VALUES (%s, %s, %s);
                """,
                (hash_token(token), student_id, expires_at),
            )
        conn.commit()
        return token
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def get_student_by_token(token):
    """
    Validate a session token and return the associated student.
    Returns None if token is invalid or expired.
    """
    conn = get_db_connection(autocommit=True)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT s.id, s.full_name, s.email, s.academic_program, s.role, s.created_at
                FROM student_sessions sess
                JOIN students s ON sess.student_id = s.id
                WHERE sess.token_hash = %s AND sess.expires_at > NOW();
                """,
                (hash_token(token),),
            )
            return cur.fetchone()
    finally:
        conn.close()


def delete_session(token):
    """Delete a session token on logout."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM student_sessions WHERE token_hash = %s;", (hash_token(token),))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
