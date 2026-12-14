"""Stored study plan sessions."""

from db.connection import get_db_connection

SESSION_SELECT = """
    SELECT s.id, s.topic_id, s.session_date, s.hours, s.status,
           t.topic_name, t.course_id, c.course_name, c.course_code
    FROM study_sessions s
    JOIN topics t ON t.id = s.topic_id
    JOIN courses c ON c.id = t.course_id
"""


def get_sessions(student_id, start, end):
    """Stored sessions between two dates (inclusive), by date then id."""
    conn = get_db_connection(autocommit=True)
    try:
        with conn.cursor() as cur:
            cur.execute(
                SESSION_SELECT
                + """
                WHERE s.student_id = %s AND s.session_date BETWEEN %s AND %s
                ORDER BY s.session_date, s.id;
                """,
                (student_id, start, end),
            )
            return cur.fetchall()
    finally:
        conn.close()


def get_last_session_date(student_id):
    conn = get_db_connection(autocommit=True)
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT MAX(session_date) AS last, MIN(session_date) AS first FROM study_sessions WHERE student_id = %s;",
                (student_id,),
            )
            return cur.fetchone()
    finally:
        conn.close()


def get_plan_generated_at(student_id):
    conn = get_db_connection(autocommit=True)
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT plan_generated_at FROM students WHERE id = %s;", (student_id,))
            row = cur.fetchone()
            return row["plan_generated_at"] if row else None
    finally:
        conn.close()


def replace_planned_sessions(student_id, today, sessions):
    """
    Store a newly generated plan: sessions still planned from ``today`` on are
    removed and ``sessions`` (topic_id, date, hours) inserted, in one
    transaction. Sessions already done or skipped are kept as they are.
    """
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "DELETE FROM study_sessions WHERE student_id = %s AND status = 'planned' AND session_date >= %s;",
                (student_id, today),
            )
            for topic_id, day, hours in sessions:
                cur.execute(
                    "INSERT INTO study_sessions (student_id, topic_id, session_date, hours) VALUES (%s, %s, %s, %s);",
                    (student_id, topic_id, day, hours),
                )
            cur.execute("UPDATE students SET plan_generated_at = CURRENT_TIMESTAMP WHERE id = %s;", (student_id,))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def set_session_status(session_id, student_id, status):
    """Mark one of the student's sessions planned, done or skipped. Returns the session or None."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE study_sessions SET status = %s, updated_at = CURRENT_TIMESTAMP
                WHERE id = %s AND student_id = %s RETURNING id;
                """,
                (status, session_id, student_id),
            )
            if not cur.fetchone():
                conn.rollback()
                return None
            cur.execute(SESSION_SELECT + " WHERE s.id = %s;", (session_id,))
            row = cur.fetchone()
        conn.commit()
        return row
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def get_done_hours_by_topic(student_id):
    """Hours of sessions marked done, per topic id."""
    conn = get_db_connection(autocommit=True)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT topic_id, SUM(hours) AS hours FROM study_sessions
                WHERE student_id = %s AND status = 'done' GROUP BY topic_id;
                """,
                (student_id,),
            )
            return {r["topic_id"]: float(r["hours"]) for r in cur.fetchall()}
    finally:
        conn.close()
