"""Diagnostic quiz questions and attempts."""

from psycopg2.extras import Json

from db.connection import get_db_connection


def _owns_topic(cur, topic_id, student_id):
    cur.execute(
        """
        SELECT t.id, t.readiness_status FROM topics t
        JOIN courses c ON t.course_id = c.id
        WHERE t.id = %s AND c.student_id = %s;
        """,
        (topic_id, student_id),
    )
    return cur.fetchone()


def get_quiz_questions(topic_id):
    """A topic's questions in the order they were written (ownership checked by the caller)."""
    conn = get_db_connection(autocommit=True)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, question, options, correct_index, explanation, created_at
                FROM quiz_questions WHERE topic_id = %s ORDER BY id;
                """,
                (topic_id,),
            )
            return cur.fetchall()
    finally:
        conn.close()


def get_quiz_attempts(topic_id, limit=10):
    """A topic's latest attempts, newest first."""
    conn = get_db_connection(autocommit=True)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, correct, total, score_percent, suggested_readiness, taken_at
                FROM quiz_attempts WHERE topic_id = %s
                ORDER BY taken_at DESC, id DESC LIMIT %s;
                """,
                (topic_id, limit),
            )
            return cur.fetchall()
    finally:
        conn.close()


def create_quiz_question(topic_id, question, max_questions):
    """Add a question. Returns (row, error) where error names a full quiz."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            # Lock the topic row so two requests cannot both pass the count check
            cur.execute("SELECT id FROM topics WHERE id = %s FOR UPDATE;", (topic_id,))
            cur.execute("SELECT COUNT(*) AS n FROM quiz_questions WHERE topic_id = %s;", (topic_id,))
            if cur.fetchone()["n"] >= max_questions:
                return None, f"A topic can have at most {max_questions} questions."
            cur.execute(
                """
                INSERT INTO quiz_questions (topic_id, question, options, correct_index, explanation)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id, question, options, correct_index, explanation, created_at;
                """,
                (
                    topic_id,
                    question["question"],
                    Json(question["options"]),
                    question["correct_index"],
                    question["explanation"],
                ),
            )
            row = cur.fetchone()
        conn.commit()
        return row, None
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def update_quiz_question(topic_id, question_id, question):
    """Change a question of the topic. Returns the row, or None when it is not there."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE quiz_questions
                SET question = %s, options = %s, correct_index = %s, explanation = %s
                WHERE id = %s AND topic_id = %s
                RETURNING id, question, options, correct_index, explanation, created_at;
                """,
                (
                    question["question"],
                    Json(question["options"]),
                    question["correct_index"],
                    question["explanation"],
                    question_id,
                    topic_id,
                ),
            )
            row = cur.fetchone()
        conn.commit()
        return row
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def delete_quiz_question(topic_id, question_id):
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "DELETE FROM quiz_questions WHERE id = %s AND topic_id = %s RETURNING id;", (question_id, topic_id)
            )
            deleted = cur.fetchone()
        conn.commit()
        return deleted is not None
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def record_quiz_attempt(topic_id, marked, suggested_readiness):
    """Store a marked attempt; returns its row."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO quiz_attempts (topic_id, correct, total, score_percent, suggested_readiness, answers)
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING id, correct, total, score_percent, suggested_readiness, taken_at;
                """,
                (
                    topic_id,
                    marked["correct"],
                    marked["total"],
                    marked["percent"],
                    suggested_readiness,
                    Json({str(r["question_id"]): r["chosen"] for r in marked["results"]}),
                ),
            )
            row = cur.fetchone()
        conn.commit()
        return row
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def set_topic_readiness(topic_id, student_id, readiness_status):
    """
    Change only a topic's readiness (used to accept a quiz suggestion) and
    record the change in its history (FR-36). Returns the topic or None.
    """
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            existing = _owns_topic(cur, topic_id, student_id)
            if not existing:
                return None
            cur.execute(
                """
                UPDATE topics SET readiness_status = %s WHERE id = %s
                RETURNING id, course_id, topic_name, confidence, importance, readiness_status, created_at;
                """,
                (readiness_status, topic_id),
            )
            topic = cur.fetchone()
            if existing["readiness_status"] != readiness_status:
                cur.execute(
                    "INSERT INTO topic_history (topic_id, confidence, readiness_status) VALUES (%s, %s, %s);",
                    (topic_id, topic["confidence"], readiness_status),
                )
        conn.commit()
        return topic
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
