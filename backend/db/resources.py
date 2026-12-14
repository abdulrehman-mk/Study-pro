"""YouTube search cache and saved topic videos."""

from psycopg2.extras import Json

from db.connection import get_db_connection


def get_cached_videos(query, max_age):
    """Cached results for a search no older than ``max_age`` (timedelta), or None."""
    conn = get_db_connection(autocommit=True)
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT videos FROM video_search_cache WHERE query = %s AND fetched_at > NOW() - %s;", (query, max_age)
            )
            row = cur.fetchone()
            return row["videos"] if row else None
    finally:
        conn.close()


def store_cached_videos(query, videos):
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO video_search_cache (query, videos, fetched_at)
                VALUES (%s, %s, NOW())
                ON CONFLICT (query) DO UPDATE SET videos = EXCLUDED.videos, fetched_at = NOW();
                """,
                (query, Json(videos)),
            )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def get_topic_resources(topic_id):
    """Saved videos of a topic, newest first. Check ownership before calling."""
    conn = get_db_connection(autocommit=True)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT video_id, title, channel_title, saved_at, duration_seconds, view_count, thumbnail_url
                FROM topic_resources WHERE topic_id = %s
                ORDER BY saved_at DESC, id DESC;
                """,
                (topic_id,),
            )
            return cur.fetchall()
    finally:
        conn.close()


def save_topic_resource(topic_id, video):
    """Save a video to a topic; saving it twice keeps the first."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO topic_resources
                    (topic_id, video_id, title, channel_title, duration_seconds, view_count, thumbnail_url)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (topic_id, video_id) DO NOTHING;
                """,
                (
                    topic_id,
                    video["videoId"],
                    video["title"][:300],
                    video["channelTitle"][:200],
                    video.get("durationSeconds"),
                    video.get("viewCount"),
                    (video.get("thumbnailUrl") or "")[:300] or None,
                ),
            )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def delete_topic_resource(topic_id, video_id):
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "DELETE FROM topic_resources WHERE topic_id = %s AND video_id = %s RETURNING id;", (topic_id, video_id)
            )
            deleted = cur.fetchone() is not None
        conn.commit()
        return deleted
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def get_student_resources(student_id):
    """Every saved video of the student with its topic and course, newest first."""
    conn = get_db_connection(autocommit=True)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT r.video_id, r.title, r.channel_title, r.saved_at, r.duration_seconds,
                       r.view_count, r.thumbnail_url,
                       t.id AS topic_id, t.topic_name, c.id AS course_id, c.course_name, c.course_code
                FROM topic_resources r
                JOIN topics t ON t.id = r.topic_id
                JOIN courses c ON c.id = t.course_id
                WHERE c.student_id = %s
                ORDER BY r.saved_at DESC, r.id DESC;
                """,
                (student_id,),
            )
            return cur.fetchall()
    finally:
        conn.close()
