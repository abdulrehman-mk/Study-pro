"""Courses and their deadlines."""

from db.connection import get_db_connection


def get_student_courses(student_id):
    """Retrieve all courses for a specific student, ordered by newest first."""
    conn = get_db_connection(autocommit=True)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, student_id, course_name, course_code, exam_date, description, credit_hours, created_at
                FROM courses
                WHERE student_id = %s
                ORDER BY id DESC;
                """,
                (student_id,),
            )
            return cur.fetchall()
    finally:
        conn.close()


def get_course_by_id(course_id, student_id):
    """Retrieve a single course ensuring it belongs to the given student."""
    conn = get_db_connection(autocommit=True)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, student_id, course_name, course_code, exam_date, description, credit_hours, created_at
                FROM courses
                WHERE id = %s AND student_id = %s;
                """,
                (course_id, student_id),
            )
            return cur.fetchone()
    finally:
        conn.close()


def create_course(student_id, course_name, course_code=None, exam_date=None, description=None, credit_hours=None):
    """Create a new course for a student using parameterized query."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO courses (student_id, course_name, course_code, exam_date, description, credit_hours)
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING id, student_id, course_name, course_code, exam_date, description, credit_hours, created_at;
                """,
                (student_id, course_name, course_code, exam_date, description, credit_hours),
            )
            course = cur.fetchone()
        conn.commit()
        return course
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def update_course(
    course_id, student_id, course_name, course_code=None, exam_date=None, description=None, credit_hours=None
):
    """Update an existing course, ensuring it belongs to the student."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE courses
                SET course_name = %s, course_code = %s, exam_date = %s, description = %s, credit_hours = %s
                WHERE id = %s AND student_id = %s
                RETURNING id, student_id, course_name, course_code, exam_date, description, credit_hours, created_at;
                """,
                (course_name, course_code, exam_date, description, credit_hours, course_id, student_id),
            )
            course = cur.fetchone()
        conn.commit()
        return course
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def delete_course(course_id, student_id):
    """Delete a course, ensuring it belongs to the student."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                DELETE FROM courses
                WHERE id = %s AND student_id = %s
                RETURNING id;
                """,
                (course_id, student_id),
            )
            deleted = cur.fetchone()
        conn.commit()
        return deleted is not None
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def course_exists_for_student(student_id, course_name, exclude_id=None):
    """Check if a course with the same name already exists for the student (case-insensitive)."""
    conn = get_db_connection(autocommit=True)
    try:
        with conn.cursor() as cur:
            if exclude_id:
                cur.execute(
                    """
                    SELECT id FROM courses
                    WHERE student_id = %s AND LOWER(TRIM(course_name)) = LOWER(TRIM(%s)) AND id != %s;
                    """,
                    (student_id, course_name, exclude_id),
                )
            else:
                cur.execute(
                    """
                    SELECT id FROM courses
                    WHERE student_id = %s AND LOWER(TRIM(course_name)) = LOWER(TRIM(%s));
                    """,
                    (student_id, course_name),
                )
            return cur.fetchone() is not None
    finally:
        conn.close()


# --- Deadlines ---

DEADLINE_COLUMNS = "id, course_id, title, due_date, created_at"


def get_deadlines_for_courses(course_ids):
    """Deadlines of the given courses, soonest first. Check ownership before calling."""
    conn = get_db_connection(autocommit=True)
    try:
        with conn.cursor() as cur:
            cur.execute(
                f"SELECT {DEADLINE_COLUMNS} FROM deadlines WHERE course_id = ANY(%s) ORDER BY due_date, id;",
                (list(course_ids),),
            )
            return cur.fetchall()
    finally:
        conn.close()


def create_deadline(course_id, student_id, title, due_date):
    """Add a deadline to a course the student owns. Returns None when the course is not theirs."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                f"""
                INSERT INTO deadlines (course_id, title, due_date)
                SELECT id, %s, %s FROM courses WHERE id = %s AND student_id = %s
                RETURNING {DEADLINE_COLUMNS};
                """,
                (title, due_date, course_id, student_id),
            )
            row = cur.fetchone()
        conn.commit()
        return row
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def get_deadline(deadline_id, student_id):
    conn = get_db_connection(autocommit=True)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT d.id, d.course_id, d.title, d.due_date, d.created_at
                FROM deadlines d JOIN courses c ON c.id = d.course_id
                WHERE d.id = %s AND c.student_id = %s;
                """,
                (deadline_id, student_id),
            )
            return cur.fetchone()
    finally:
        conn.close()


def update_deadline(deadline_id, student_id, title, due_date):
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE deadlines d SET title = %s, due_date = %s
                FROM courses c
                WHERE d.id = %s AND c.id = d.course_id AND c.student_id = %s
                RETURNING d.id, d.course_id, d.title, d.due_date, d.created_at;
                """,
                (title, due_date, deadline_id, student_id),
            )
            row = cur.fetchone()
        conn.commit()
        return row
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def delete_deadline(deadline_id, student_id):
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                DELETE FROM deadlines d USING courses c
                WHERE d.id = %s AND c.id = d.course_id AND c.student_id = %s
                RETURNING d.id;
                """,
                (deadline_id, student_id),
            )
            deleted = cur.fetchone() is not None
        conn.commit()
        return deleted
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
