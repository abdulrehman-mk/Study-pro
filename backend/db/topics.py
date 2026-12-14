"""Topics: listing, editing, history and ordering."""

from db.connection import get_db_connection
from db.courses import get_deadlines_for_courses


def get_student_topics_count(student_id):
    """Return total number of topics across all courses belonging to the student."""
    conn = get_db_connection(autocommit=True)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT COUNT(t.id) as total_topics
                FROM topics t
                JOIN courses c ON t.course_id = c.id
                WHERE c.student_id = %s;
                """,
                (student_id,),
            )
            row = cur.fetchone()
            return row["total_topics"] if row else 0
    finally:
        conn.close()


def get_course_topics(course_id, student_id):
    """
    Retrieve all topics for a given course, verifying course ownership.
    Returns None if the course does not belong to the student.
    One query: the LEFT JOIN returns no rows when the course is not the student's.
    """
    conn = get_db_connection(autocommit=True)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT t.id, t.course_id, t.topic_name, t.confidence, t.importance, t.readiness_status, t.created_at,
                       (SELECT qa.score_percent FROM quiz_attempts qa
                        WHERE qa.topic_id = t.id ORDER BY qa.taken_at DESC, qa.id DESC LIMIT 1) AS latest_quiz_score
                FROM courses c
                LEFT JOIN topics t ON t.course_id = c.id
                WHERE c.id = %s AND c.student_id = %s
                ORDER BY t.position ASC NULLS LAST, t.id ASC;
                """,
                (course_id, student_id),
            )
            rows = cur.fetchall()
        if not rows:
            return None
        return [r for r in rows if r["id"] is not None]
    finally:
        conn.close()


def get_courses_with_topics(student_id):
    """
    All of a student's courses (newest first), each with a ``topics`` list in
    creation order. One joined query instead of one query per course.
    """
    conn = get_db_connection(autocommit=True)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT c.id AS c_id, c.student_id, c.course_name, c.course_code, c.exam_date,
                       c.description, c.credit_hours, c.created_at AS c_created_at,
                       t.id AS t_id, t.topic_name, t.confidence, t.importance,
                       t.readiness_status, t.created_at AS t_created_at,
                       (SELECT qa.score_percent FROM quiz_attempts qa
                        WHERE qa.topic_id = t.id ORDER BY qa.taken_at DESC, qa.id DESC LIMIT 1) AS latest_quiz_score
                FROM courses c
                LEFT JOIN topics t ON t.course_id = c.id
                WHERE c.student_id = %s
                ORDER BY c.id DESC, t.position ASC NULLS LAST, t.id ASC;
                """,
                (student_id,),
            )
            rows = cur.fetchall()
    finally:
        conn.close()

    courses = {}
    for r in rows:
        course = courses.get(r["c_id"])
        if course is None:
            course = courses[r["c_id"]] = {
                "id": r["c_id"],
                "student_id": r["student_id"],
                "course_name": r["course_name"],
                "course_code": r["course_code"],
                "exam_date": r["exam_date"],
                "description": r["description"],
                "credit_hours": r["credit_hours"],
                "created_at": r["c_created_at"],
                "topics": [],
                "deadlines": [],
            }
        if r["t_id"] is not None:
            course["topics"].append(
                {
                    "id": r["t_id"],
                    "course_id": r["c_id"],
                    "topic_name": r["topic_name"],
                    "confidence": r["confidence"],
                    "importance": r["importance"],
                    "readiness_status": r["readiness_status"],
                    "created_at": r["t_created_at"],
                    "latest_quiz_score": r["latest_quiz_score"],
                }
            )
    if courses:
        for d in get_deadlines_for_courses(list(courses)):
            courses[d["course_id"]]["deadlines"].append(d)
    return list(courses.values())  # dicts keep insertion order, so newest first


def create_topic(
    course_id, student_id, topic_name, confidence=None, importance=None, readiness_status="Not Yet Assessed"
):
    """
    Create a new topic for a course after verifying the course belongs to the student.
    Returns (topic_dict, error_message).
    """
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            # 1. Verify course ownership
            cur.execute("SELECT id FROM courses WHERE id = %s AND student_id = %s;", (course_id, student_id))
            if not cur.fetchone():
                return None, "Course not found or access denied."

            # 2. Check for duplicate topic in the same course
            cur.execute(
                "SELECT id FROM topics WHERE course_id = %s AND LOWER(TRIM(topic_name)) = LOWER(TRIM(%s));",
                (course_id, topic_name.strip()),
            )
            if cur.fetchone():
                return None, "A topic with this name already exists in this course."

            # 3. Insert topic
            cur.execute(
                """
                INSERT INTO topics (course_id, topic_name, confidence, importance, readiness_status, position)
                VALUES (%s, %s, %s, %s, %s,
                        (SELECT COALESCE(MAX(position), 0) + 1 FROM topics WHERE course_id = %s))
                RETURNING id, course_id, topic_name, confidence, importance, readiness_status, created_at;
                """,
                (course_id, topic_name, confidence, importance, readiness_status, course_id),
            )
            topic = cur.fetchone()
            # Keep a dated record of the self-assessment (FR-36)
            cur.execute(
                "INSERT INTO topic_history (topic_id, confidence, readiness_status) VALUES (%s, %s, %s);",
                (topic["id"], confidence, readiness_status),
            )
        conn.commit()
        return topic, None
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def update_topic(
    topic_id, student_id, topic_name, confidence=None, importance=None, readiness_status="Not Yet Assessed"
):
    """
    Update an existing topic after verifying ownership through its course.
    Returns (updated_topic_dict, error_message).
    """
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            # 1. Verify topic exists and belongs to a course owned by student
            cur.execute(
                """
                SELECT t.id, t.course_id, t.confidence, t.readiness_status
                FROM topics t
                JOIN courses c ON t.course_id = c.id
                WHERE t.id = %s AND c.student_id = %s;
                """,
                (topic_id, student_id),
            )
            existing = cur.fetchone()
            if not existing:
                return None, "Topic not found or access denied."

            course_id = existing["course_id"]

            # 2. Check duplicate topic name in the same course
            cur.execute(
                """
                SELECT id FROM topics
                WHERE course_id = %s AND LOWER(TRIM(topic_name)) = LOWER(TRIM(%s)) AND id != %s;
                """,
                (course_id, topic_name.strip(), topic_id),
            )
            if cur.fetchone():
                return None, "A topic with this name already exists in this course."

            # 3. Update topic
            cur.execute(
                """
                UPDATE topics
                SET topic_name = %s, confidence = %s, importance = %s, readiness_status = %s
                WHERE id = %s
                RETURNING id, course_id, topic_name, confidence, importance, readiness_status, created_at;
                """,
                (topic_name, confidence, importance, readiness_status, topic_id),
            )
            topic = cur.fetchone()

            # Only an actual change of confidence or readiness is history (FR-36)
            if (existing["confidence"], existing["readiness_status"]) != (confidence, readiness_status):
                cur.execute(
                    "INSERT INTO topic_history (topic_id, confidence, readiness_status) VALUES (%s, %s, %s);",
                    (topic_id, confidence, readiness_status),
                )
        conn.commit()
        return topic, None
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def get_topic_history(topic_id, student_id):
    """
    Dated confidence and readiness records of a topic the student owns, oldest
    first. Returns None when the topic is not theirs.
    """
    conn = get_db_connection(autocommit=True)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT t.id FROM topics t
                JOIN courses c ON t.course_id = c.id
                WHERE t.id = %s AND c.student_id = %s;
                """,
                (topic_id, student_id),
            )
            if not cur.fetchone():
                return None
            cur.execute(
                """
                SELECT confidence, readiness_status, recorded_at
                FROM topic_history WHERE topic_id = %s
                ORDER BY recorded_at, id;
                """,
                (topic_id,),
            )
            return cur.fetchall()
    finally:
        conn.close()


def get_topic_context(topic_id, student_id):
    """The topic's name and its course's name, or None when the topic is not the student's."""
    conn = get_db_connection(autocommit=True)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT t.id, t.topic_name, t.readiness_status, c.course_name
                FROM topics t
                JOIN courses c ON t.course_id = c.id
                WHERE t.id = %s AND c.student_id = %s;
                """,
                (topic_id, student_id),
            )
            return cur.fetchone()
    finally:
        conn.close()


def delete_topic(topic_id, student_id):
    """
    Delete a topic after verifying ownership through its course.
    Returns True if deleted, False if not found or unauthorized.
    """
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                DELETE FROM topics t
                USING courses c
                WHERE t.course_id = c.id AND t.id = %s AND c.student_id = %s
                RETURNING t.id;
                """,
                (topic_id, student_id),
            )
            deleted = cur.fetchone()
        conn.commit()
        return deleted is not None
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def reorder_topics(course_id, student_id, topic_ids):
    """
    Save the order of a course's topics. ``topic_ids`` must be exactly the
    course's topics. Returns False when the course is not the student's or
    the list does not match.
    """
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT t.id FROM topics t JOIN courses c ON c.id = t.course_id
                WHERE c.id = %s AND c.student_id = %s;
                """,
                (course_id, student_id),
            )
            existing = {r["id"] for r in cur.fetchall()}
            if not existing or existing != set(topic_ids) or len(topic_ids) != len(existing):
                return False
            for position, topic_id in enumerate(topic_ids, start=1):
                cur.execute("UPDATE topics SET position = %s WHERE id = %s;", (position, topic_id))
        conn.commit()
        return True
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
