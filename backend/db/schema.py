"""Creates and upgrades the database tables (safe to run on every start)."""

import logging

import psycopg2
import psycopg2.extensions

from db.connection import get_database_url, get_db_connection

logger = logging.getLogger(__name__)


def init_db():
    """
    Safely initialize the database schema.
    Uses CREATE TABLE IF NOT EXISTS so existing objects are never dropped or recreated.
    """
    db_url = get_database_url()
    if not db_url or "username:password" in db_url:
        return

    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            # 1. Students table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS students (
                    id SERIAL PRIMARY KEY,
                    full_name VARCHAR(255) NOT NULL,
                    email VARCHAR(255) UNIQUE NOT NULL,
                    password_hash VARCHAR(255) NOT NULL,
                    academic_program VARCHAR(255) NOT NULL,
                    role VARCHAR(10) NOT NULL DEFAULT 'student' CHECK (role IN ('student', 'admin')),
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
                );
            """)

            # 2. Student sessions. Only a SHA-256 hash of each token is stored,
            #    so a leaked database cannot be used to sign in.
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS student_sessions (
                    id SERIAL PRIMARY KEY,
                    token_hash VARCHAR(64) UNIQUE NOT NULL,
                    student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
                    expires_at TIMESTAMP WITH TIME ZONE NOT NULL
                );
            """)
            # Databases from before hashing kept the raw token: hash it in
            # place so everyone stays signed in, then drop the raw column
            cursor.execute("""
                DO $$
                BEGIN
                    IF EXISTS (SELECT 1 FROM information_schema.columns
                               WHERE table_name = 'student_sessions' AND column_name = 'token') THEN
                        ALTER TABLE student_sessions ADD COLUMN IF NOT EXISTS token_hash VARCHAR(64);
                        UPDATE student_sessions
                        SET token_hash = encode(sha256(convert_to(token, 'UTF8')), 'hex');
                        ALTER TABLE student_sessions DROP COLUMN token;
                        ALTER TABLE student_sessions ALTER COLUMN token_hash SET NOT NULL;
                        ALTER TABLE student_sessions ADD CONSTRAINT student_sessions_token_hash_key UNIQUE (token_hash);
                    END IF;
                END $$;
            """)

            # 3. Courses table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS courses (
                    id SERIAL PRIMARY KEY,
                    student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
                    course_name VARCHAR(150) NOT NULL,
                    course_code VARCHAR(50),
                    exam_date DATE,
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
                );
            """)

            # 4. Topics table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS topics (
                    id SERIAL PRIMARY KEY,
                    course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
                    topic_name VARCHAR(200) NOT NULL,
                    confidence VARCHAR(10) CHECK (confidence IS NULL OR confidence IN ('Low', 'Medium', 'High')),
                    importance VARCHAR(10) CHECK (importance IS NULL OR importance IN ('Low', 'Medium', 'High')),
                    readiness_status VARCHAR(40) DEFAULT 'Not Yet Assessed',
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
                );
            """)

            # 5. Password reset tokens table (stores only SHA-256 token hashes, 15-minute expiration)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS password_reset_tokens (
                    id SERIAL PRIMARY KEY,
                    student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
                    token_hash VARCHAR(64) NOT NULL UNIQUE,
                    expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
                    used BOOLEAN DEFAULT FALSE NOT NULL,
                    used_at TIMESTAMP WITH TIME ZONE,
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
                );
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_password_reset_tokens_hash
                ON password_reset_tokens(token_hash);
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_password_reset_tokens_student
                ON password_reset_tokens(student_id);
            """)

            # 6. Rate limits for emailed codes (rolling window per email and per IP).
            #    Earlier versions only limited password resets under another name.
            cursor.execute("""
                DO $$
                BEGIN
                    IF to_regclass('password_reset_rate_limits') IS NOT NULL
                       AND to_regclass('auth_rate_limits') IS NULL THEN
                        ALTER TABLE password_reset_rate_limits RENAME TO auth_rate_limits;
                        ALTER INDEX IF EXISTS idx_pw_reset_rate_limits_lookup RENAME TO idx_auth_rate_limits_lookup;
                    END IF;
                END $$;
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS auth_rate_limits (
                    id SERIAL PRIMARY KEY,
                    identifier_type VARCHAR(10) NOT NULL,
                    identifier_hash VARCHAR(64) NOT NULL,
                    requested_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
                );
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_auth_rate_limits_lookup
                ON auth_rate_limits(identifier_type, identifier_hash, requested_at);
            """)

            # 7. One-time email codes. Only a scrypt hash of the code is stored;
            #    a pending sign-up keeps its details in payload until verified.
            cursor.execute("""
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
            """)

            # 8. Upgrades for databases created before a column existed (no-ops otherwise)
            cursor.execute("ALTER TABLE courses ADD COLUMN IF NOT EXISTS exam_date DATE;")
            cursor.execute("""
                ALTER TABLE topics ADD COLUMN IF NOT EXISTS importance VARCHAR(10)
                CHECK (importance IS NULL OR importance IN ('Low', 'Medium', 'High'));
            """)
            cursor.execute("""
                ALTER TABLE students ADD COLUMN IF NOT EXISTS role VARCHAR(10) NOT NULL DEFAULT 'student'
                CHECK (role IN ('student', 'admin'));
            """)

            # 9. Hours a student can study on each weekday (0 = Monday). A missing
            #    row means the day has not been set yet.
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS study_hours (
                    student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
                    weekday SMALLINT NOT NULL CHECK (weekday BETWEEN 0 AND 6),
                    hours NUMERIC(3, 1) NOT NULL
                        CHECK (hours BETWEEN 0 AND 16 AND hours * 2 = TRUNC(hours * 2)),
                    PRIMARY KEY (student_id, weekday)
                );
            """)

            # 10. Every confidence or readiness value a topic has had, with its date
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS topic_history (
                    id SERIAL PRIMARY KEY,
                    topic_id INTEGER NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
                    confidence VARCHAR(10),
                    readiness_status VARCHAR(40) NOT NULL,
                    recorded_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_topic_history_topic
                ON topic_history(topic_id, recorded_at);
            """)

            # 11. YouTube search results, shared by query, so repeat visits do
            #     not spend the API's daily quota
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS video_search_cache (
                    query VARCHAR(400) PRIMARY KEY,
                    videos JSONB NOT NULL,
                    fetched_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
            """)

            # 12. Videos a student saved to a topic
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS topic_resources (
                    id SERIAL PRIMARY KEY,
                    topic_id INTEGER NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
                    video_id VARCHAR(11) NOT NULL,
                    title VARCHAR(300) NOT NULL,
                    channel_title VARCHAR(200) NOT NULL DEFAULT '',
                    saved_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE (topic_id, video_id)
                );
            """)

            # 13. Diagnostic quiz questions a student wrote for a topic
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS quiz_questions (
                    id SERIAL PRIMARY KEY,
                    topic_id INTEGER NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
                    question VARCHAR(300) NOT NULL,
                    options JSONB NOT NULL,
                    correct_index SMALLINT NOT NULL CHECK (correct_index BETWEEN 0 AND 9),
                    explanation VARCHAR(300),
                    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_quiz_questions_topic ON quiz_questions(topic_id, id);
            """)

            # 14. Marked quiz attempts: the score and the readiness it suggested
            #     (FR-34). Answers are kept so an attempt can be reviewed later.
            cursor.execute("""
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
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_quiz_attempts_topic ON quiz_attempts(topic_id, taken_at);
            """)

            # 15. Course details and topic order (proposal 11.1 "Subject and
            #     Topic Organization"); both optional, so old rows stay valid
            cursor.execute("ALTER TABLE courses ADD COLUMN IF NOT EXISTS description VARCHAR(500);")
            cursor.execute("""
                ALTER TABLE courses ADD COLUMN IF NOT EXISTS credit_hours SMALLINT
                CHECK (credit_hours IS NULL OR credit_hours BETWEEN 1 AND 6);
            """)
            cursor.execute("ALTER TABLE topics ADD COLUMN IF NOT EXISTS position INTEGER;")
            cursor.execute("UPDATE topics SET position = id WHERE position IS NULL;")

            # 16. Assignment and other deadlines of a course (ERD
            #     student_courses.assignment_due_date, held per deadline here so
            #     a course can have several)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS deadlines (
                    id SERIAL PRIMARY KEY,
                    course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
                    title VARCHAR(150) NOT NULL,
                    due_date DATE NOT NULL,
                    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
            """)
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_deadlines_course ON deadlines(course_id, due_date);")

            # 17. Stored study sessions of a generated plan (ERD study_sessions).
            #     A student marks each one done or skipped; regenerating the
            #     plan replaces only sessions still planned from today on.
            cursor.execute("""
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
            """)
            cursor.execute(
                "CREATE INDEX IF NOT EXISTS idx_study_sessions_student ON study_sessions(student_id, session_date);"
            )
            cursor.execute("ALTER TABLE students ADD COLUMN IF NOT EXISTS plan_generated_at TIMESTAMP WITH TIME ZONE;")

            # 18. Video length and views shown with saved and suggested videos
            cursor.execute("ALTER TABLE topic_resources ADD COLUMN IF NOT EXISTS duration_seconds INTEGER;")
            cursor.execute("ALTER TABLE topic_resources ADD COLUMN IF NOT EXISTS view_count BIGINT;")
            cursor.execute("ALTER TABLE topic_resources ADD COLUMN IF NOT EXISTS thumbnail_url VARCHAR(300);")
        conn.commit()
    except Exception as e:
        if conn:
            conn.rollback()
        logger.error("Database initialization error: %s", e)
    finally:
        if conn:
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

        return {"success": True, "message": "Successfully connected to Neon PostgreSQL!", "version": db_version}
    except Exception as e:
        return {"success": False, "message": "Database connection failed.", "error": str(e)}
    finally:
        if conn is not None:
            conn.close()
