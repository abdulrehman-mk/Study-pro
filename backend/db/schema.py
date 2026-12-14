"""Creates and upgrades the database tables (safe to run on every start)."""

import logging

import psycopg2
import psycopg2.extensions

from db.connection import get_database_url, get_db_connection

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Tables, in creation order (a table only references tables above it).
# Each holds every column the code uses, so a new database needs nothing else.
# ---------------------------------------------------------------------------
TABLES = {
    "students": """
        CREATE TABLE IF NOT EXISTS students (
            id SERIAL PRIMARY KEY,
            full_name VARCHAR(255) NOT NULL,
            email VARCHAR(255) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL,
            academic_program VARCHAR(255) NOT NULL,
            role VARCHAR(10) NOT NULL DEFAULT 'student' CHECK (role IN ('student', 'admin')),
            plan_generated_at TIMESTAMP WITH TIME ZONE,
            created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
        );
    """,
    # Only a SHA-256 hash of each session token is stored, so a leaked
    # database cannot be used to sign in.
    "student_sessions": """
        CREATE TABLE IF NOT EXISTS student_sessions (
            id SERIAL PRIMARY KEY,
            token_hash VARCHAR(64) UNIQUE NOT NULL,
            student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
            created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
            expires_at TIMESTAMP WITH TIME ZONE NOT NULL
        );
    """,
    "courses": """
        CREATE TABLE IF NOT EXISTS courses (
            id SERIAL PRIMARY KEY,
            student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
            course_name VARCHAR(150) NOT NULL,
            course_code VARCHAR(50),
            exam_date DATE,
            description VARCHAR(500),
            credit_hours SMALLINT CHECK (credit_hours IS NULL OR credit_hours BETWEEN 1 AND 6),
            created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
        );
    """,
    "topics": """
        CREATE TABLE IF NOT EXISTS topics (
            id SERIAL PRIMARY KEY,
            course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
            topic_name VARCHAR(200) NOT NULL,
            confidence VARCHAR(10) CHECK (confidence IS NULL OR confidence IN ('Low', 'Medium', 'High')),
            importance VARCHAR(10) CHECK (importance IS NULL OR importance IN ('Low', 'Medium', 'High')),
            readiness_status VARCHAR(40) DEFAULT 'Not Yet Assessed',
            position INTEGER,
            created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
        );
    """,
    # Password reset tokens (SHA-256 hashes only, 15-minute expiry)
    "password_reset_tokens": """
        CREATE TABLE IF NOT EXISTS password_reset_tokens (
            id SERIAL PRIMARY KEY,
            student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
            token_hash VARCHAR(64) NOT NULL UNIQUE,
            expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
            used BOOLEAN DEFAULT FALSE NOT NULL,
            used_at TIMESTAMP WITH TIME ZONE,
            created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
        );
    """,
    # Rate limits for emailed codes and sign-in failures (rolling window per email and per IP)
    "auth_rate_limits": """
        CREATE TABLE IF NOT EXISTS auth_rate_limits (
            id SERIAL PRIMARY KEY,
            identifier_type VARCHAR(10) NOT NULL,
            identifier_hash VARCHAR(64) NOT NULL,
            requested_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
        );
    """,
    # One-time email codes. Only a scrypt hash of the code is stored; a
    # pending sign-up keeps its details in payload until verified.
    "email_codes": """
        CREATE TABLE IF NOT EXISTS email_codes (
            id SERIAL PRIMARY KEY,
            purpose VARCHAR(10) NOT NULL CHECK (purpose IN ('signup', 'reset')),
            email VARCHAR(255) NOT NULL,
            code_hash VARCHAR(255) NOT NULL,
            payload JSONB,
            attempts SMALLINT NOT NULL DEFAULT 0,
            sent_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
            UNIQUE (purpose, email)
        );
    """,
    # Hours a student can study on each weekday (0 = Monday). A missing row
    # means the day has not been set yet.
    "study_hours": """
        CREATE TABLE IF NOT EXISTS study_hours (
            student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
            weekday SMALLINT NOT NULL CHECK (weekday BETWEEN 0 AND 6),
            hours NUMERIC(3, 1) NOT NULL
                CHECK (hours BETWEEN 0 AND 16 AND hours * 2 = TRUNC(hours * 2)),
            PRIMARY KEY (student_id, weekday)
        );
    """,
    # Every confidence or readiness value a topic has had, with its date
    "topic_history": """
        CREATE TABLE IF NOT EXISTS topic_history (
            id SERIAL PRIMARY KEY,
            topic_id INTEGER NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
            confidence VARCHAR(10),
            readiness_status VARCHAR(40) NOT NULL,
            recorded_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
    """,
    # YouTube search results, shared by query, so repeat visits do not spend
    # the API's daily quota
    "video_search_cache": """
        CREATE TABLE IF NOT EXISTS video_search_cache (
            query VARCHAR(400) PRIMARY KEY,
            videos JSONB NOT NULL,
            fetched_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
    """,
    # Videos a student saved to a topic
    "topic_resources": """
        CREATE TABLE IF NOT EXISTS topic_resources (
            id SERIAL PRIMARY KEY,
            topic_id INTEGER NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
            video_id VARCHAR(11) NOT NULL,
            title VARCHAR(300) NOT NULL,
            channel_title VARCHAR(200) NOT NULL DEFAULT '',
            duration_seconds INTEGER,
            view_count BIGINT,
            thumbnail_url VARCHAR(300),
            saved_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            UNIQUE (topic_id, video_id)
        );
    """,
    # Diagnostic quiz questions a student wrote for a topic
    "quiz_questions": """
        CREATE TABLE IF NOT EXISTS quiz_questions (
            id SERIAL PRIMARY KEY,
            topic_id INTEGER NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
            question VARCHAR(300) NOT NULL,
            options JSONB NOT NULL,
            correct_index SMALLINT NOT NULL CHECK (correct_index BETWEEN 0 AND 9),
            explanation VARCHAR(300),
            created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
    """,
    # Marked quiz attempts: the score and the readiness it suggested (FR-34).
    # Answers are kept so an attempt can be reviewed later.
    "quiz_attempts": """
        CREATE TABLE IF NOT EXISTS quiz_attempts (
            id SERIAL PRIMARY KEY,
            topic_id INTEGER NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
            correct SMALLINT NOT NULL,
            total SMALLINT NOT NULL CHECK (total > 0),
            score_percent SMALLINT NOT NULL CHECK (score_percent BETWEEN 0 AND 100),
            suggested_readiness VARCHAR(40) NOT NULL,
            answers JSONB NOT NULL,
            taken_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
    """,
    # Assignment and other deadlines of a course (several per course)
    "deadlines": """
        CREATE TABLE IF NOT EXISTS deadlines (
            id SERIAL PRIMARY KEY,
            course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
            title VARCHAR(150) NOT NULL,
            due_date DATE NOT NULL,
            created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
    """,
    # Stored study sessions of a generated plan. A student marks each one done
    # or skipped; regenerating the plan replaces only sessions still planned
    # from today on.
    "study_sessions": """
        CREATE TABLE IF NOT EXISTS study_sessions (
            id SERIAL PRIMARY KEY,
            student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
            topic_id INTEGER NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
            session_date DATE NOT NULL,
            hours NUMERIC(3, 1) NOT NULL CHECK (hours > 0 AND hours <= 16),
            status VARCHAR(10) NOT NULL DEFAULT 'planned'
                CHECK (status IN ('planned', 'done', 'skipped')),
            created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
    """,
}

INDEXES = [
    "CREATE INDEX IF NOT EXISTS idx_password_reset_tokens_hash ON password_reset_tokens(token_hash);",
    "CREATE INDEX IF NOT EXISTS idx_password_reset_tokens_student ON password_reset_tokens(student_id);",
    "CREATE INDEX IF NOT EXISTS idx_auth_rate_limits_lookup"
    " ON auth_rate_limits(identifier_type, identifier_hash, requested_at);",
    "CREATE INDEX IF NOT EXISTS idx_topic_history_topic ON topic_history(topic_id, recorded_at);",
    "CREATE INDEX IF NOT EXISTS idx_quiz_questions_topic ON quiz_questions(topic_id, id);",
    "CREATE INDEX IF NOT EXISTS idx_quiz_attempts_topic ON quiz_attempts(topic_id, taken_at);",
    "CREATE INDEX IF NOT EXISTS idx_deadlines_course ON deadlines(course_id, due_date);",
    "CREATE INDEX IF NOT EXISTS idx_study_sessions_student ON study_sessions(student_id, session_date);",
]

# Upgrades for databases made by earlier versions of StudyWise. They run
# before the tables are checked and are no-ops on an up-to-date database.
UPGRADES = [
    # Rate limits were once kept for password resets only, under another name
    """
    DO $$
    BEGIN
        IF to_regclass('password_reset_rate_limits') IS NOT NULL
           AND to_regclass('auth_rate_limits') IS NULL THEN
            ALTER TABLE password_reset_rate_limits RENAME TO auth_rate_limits;
            ALTER INDEX IF EXISTS idx_pw_reset_rate_limits_lookup RENAME TO idx_auth_rate_limits_lookup;
        END IF;
    END $$;
    """,
    # Sessions once kept the raw token: hash it in place so everyone stays
    # signed in, then drop the raw column
    """
    DO $$
    BEGIN
        IF EXISTS (SELECT 1 FROM information_schema.columns
                   WHERE table_schema = current_schema()
                     AND table_name = 'student_sessions' AND column_name = 'token') THEN
            ALTER TABLE student_sessions ADD COLUMN IF NOT EXISTS token_hash VARCHAR(64);
            UPDATE student_sessions SET token_hash = encode(sha256(convert_to(token, 'UTF8')), 'hex');
            ALTER TABLE student_sessions DROP COLUMN token;
            ALTER TABLE student_sessions ALTER COLUMN token_hash SET NOT NULL;
            ALTER TABLE student_sessions ADD CONSTRAINT student_sessions_token_hash_key UNIQUE (token_hash);
        END IF;
    END $$;
    """,
    "ALTER TABLE IF EXISTS courses ADD COLUMN IF NOT EXISTS exam_date DATE;",
    "ALTER TABLE IF EXISTS courses ADD COLUMN IF NOT EXISTS description VARCHAR(500);",
    "ALTER TABLE IF EXISTS courses ADD COLUMN IF NOT EXISTS credit_hours SMALLINT"
    " CHECK (credit_hours IS NULL OR credit_hours BETWEEN 1 AND 6);",
    "ALTER TABLE IF EXISTS topics ADD COLUMN IF NOT EXISTS importance VARCHAR(10)"
    " CHECK (importance IS NULL OR importance IN ('Low', 'Medium', 'High'));",
    "ALTER TABLE IF EXISTS topics ADD COLUMN IF NOT EXISTS position INTEGER;",
    "ALTER TABLE IF EXISTS students ADD COLUMN IF NOT EXISTS role VARCHAR(10) NOT NULL DEFAULT 'student'"
    " CHECK (role IN ('student', 'admin'));",
    "ALTER TABLE IF EXISTS students ADD COLUMN IF NOT EXISTS plan_generated_at TIMESTAMP WITH TIME ZONE;",
    "ALTER TABLE IF EXISTS topic_resources ADD COLUMN IF NOT EXISTS duration_seconds INTEGER;",
    "ALTER TABLE IF EXISTS topic_resources ADD COLUMN IF NOT EXISTS view_count BIGINT;",
    "ALTER TABLE IF EXISTS topic_resources ADD COLUMN IF NOT EXISTS thumbnail_url VARCHAR(300);",
]

_NOT_COLUMNS = {"primary", "unique", "check", "foreign", "constraint"}


def expected_columns(ddl):
    """Column names in a CREATE TABLE statement (first word of each column line)."""
    body = ddl[ddl.index("(") + 1 : ddl.rindex(")")]
    names = set()
    for line in body.splitlines():
        words = line.strip().split()
        if len(words) >= 2 and words[0].isidentifier() and words[0].lower() not in _NOT_COLUMNS:
            if words[1][0].isupper():  # a type such as INTEGER, not a CHECK continuation
                names.add(words[0].lower())
    return names


def _existing_columns(cursor, table):
    cursor.execute(
        """
        SELECT column_name FROM information_schema.columns
        WHERE table_schema = current_schema() AND table_name = %s;
        """,
        (table,),
    )
    return {row["column_name"] for row in cursor.fetchall()}


def _set_aside(cursor, table, missing, suffix):
    """Rename a table that does not match StudyWise so a correct one can be created.
    Its rows are kept in the renamed table; nothing is deleted."""
    new_name = f"{table}_old_{suffix}"
    logger.warning(
        "Table %s has a different layout (missing columns: %s). Renaming it to %s and creating a new %s.",
        table,
        ", ".join(sorted(missing)),
        new_name,
        table,
    )
    cursor.execute("SELECT indexname FROM pg_indexes WHERE schemaname = current_schema() AND tablename = %s;", (table,))
    indexes = [row["indexname"] for row in cursor.fetchall()]
    cursor.execute(f'ALTER TABLE "{table}" RENAME TO "{new_name}";')
    # Free the index names so the new table can use them
    for index in indexes:
        cursor.execute(f'ALTER INDEX IF EXISTS "{index}" RENAME TO "{index[:40]}_old_{suffix}";')


def init_db():
    """
    Create missing tables and upgrade older ones (safe to run on every start).
    Existing rows are never deleted. A table with the right name but a layout
    StudyWise cannot use is renamed to <table>_old_<date> and a new one is made.
    Raises an error naming the failing step if the database cannot be prepared.
    """
    db_url = get_database_url()
    if not db_url or "username:password" in db_url:
        return

    conn = get_db_connection()
    step = "connecting"
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT to_char(now(), 'YYYYMMDDHH24MISS') AS stamp;")
            suffix = cursor.fetchone()["stamp"]

            for i, sql in enumerate(UPGRADES, 1):
                step = f"upgrade {i}: {' '.join(sql.split())[:90]}"
                cursor.execute(sql)

            for table, ddl in TABLES.items():
                step = f"checking table {table}"
                existing = _existing_columns(cursor, table)
                missing = expected_columns(ddl) - existing
                if existing and missing:
                    _set_aside(cursor, table, missing, suffix)
                step = f"creating table {table}"
                cursor.execute(ddl)

            for sql in INDEXES:
                step = f"creating index: {sql}"
                cursor.execute(sql)

            step = "numbering topics"
            cursor.execute("UPDATE topics SET position = id WHERE position IS NULL;")
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise RuntimeError(f"Database setup failed while {step}: {e}") from e
    finally:
        conn.close()


def test_db_connection():
    """
    Test the PostgreSQL connection without modifying the database.
    Returns a dictionary with status and message.
    """
    db_url = get_database_url()

    if not db_url or "username:password" in db_url:
        return {
            "success": False,
            "message": "DATABASE_URL is not configured yet. Add your PostgreSQL connection string to backend/.env.",
        }

    conn = None
    try:
        conn = psycopg2.connect(db_url)
        with conn.cursor() as cursor:
            cursor.execute("SELECT version();")
            db_version = cursor.fetchone()[0]

        return {"success": True, "message": "Connected to PostgreSQL.", "version": db_version}
    except Exception as e:
        return {"success": False, "message": "Database connection failed.", "error": str(e)}
    finally:
        if conn is not None:
            conn.close()
