"""YouTube video suggestions and the saved resource library."""

import logging
from datetime import timedelta

from flask import Blueprint, jsonify

from db import (
    delete_topic_resource,
    get_cached_videos,
    get_student_resources,
    get_topic_resources,
    record_and_check_rate_limit,
    save_topic_resource,
    store_cached_videos,
)
from routes.common import (
    bad_request,
    get_client_ip,
    get_json_body,
    iso,
    owned_topic,
    require_student,
)
from validators import (
    validate_video_id,
)
from youtube_service import (
    YouTubeError,
    build_query,
    is_youtube_configured,
    search_videos,
)

logger = logging.getLogger(__name__)
bp = Blueprint("resources", __name__)

# YouTube searches: results are reused for a week, and a student may run
# this many new searches an hour (per account, per IP address)
VIDEO_CACHE_TTL = timedelta(days=7)
VIDEO_SEARCH_LIMITS = (20, 40)

# --- Resource library ---


@bp.route("/api/resources", methods=["GET"])
def list_resources():
    """Every video the student saved, with its topic and course (resource browsing)."""
    student, err = require_student()
    if err:
        return err
    try:
        return jsonify(
            {
                "success": True,
                "configured": is_youtube_configured(),
                "resources": [
                    {
                        **serialize_resource(r),
                        "topicId": r["topic_id"],
                        "topicName": r["topic_name"],
                        "courseId": r["course_id"],
                        "courseName": r["course_name"],
                        "courseCode": r["course_code"],
                    }
                    for r in get_student_resources(student["id"])
                ],
            }
        ), 200
    except Exception:
        logger.exception("Error loading resources")
        return jsonify({"error": "Failed to load your saved videos."}), 500


# --- YouTube resources (FR-52 to FR-57) ---


def serialize_resource(r):
    return {
        "videoId": r["video_id"],
        "title": r["title"],
        "channelTitle": r["channel_title"],
        "savedAt": iso(r["saved_at"]),
        "durationSeconds": r.get("duration_seconds"),
        "viewCount": r.get("view_count"),
        "thumbnailUrl": r.get("thumbnail_url") or f"https://i.ytimg.com/vi/{r['video_id']}/mqdefault.jpg",
    }


@bp.route("/api/topics/<int:topic_id>/videos", methods=["GET"])
def topic_videos(topic_id):
    """
    Suggested YouTube videos for a topic, plus the ones the student saved.
    Saved videos are returned even when the search itself fails (searchError).
    """
    student, topic, err = owned_topic(topic_id)
    if err:
        return err
    try:
        saved = [serialize_resource(r) for r in get_topic_resources(topic_id)]
        if not is_youtube_configured():
            return jsonify({"configured": False, "videos": [], "saved": saved}), 200

        query = build_query(topic["topic_name"], topic["course_name"])
        videos, search_error = get_cached_videos(query, VIDEO_CACHE_TTL), None
        if videos is None:
            allowed, retry_minutes, _ = record_and_check_rate_limit(
                "videos", student["email"], get_client_ip(), *VIDEO_SEARCH_LIMITS
            )
            if not allowed:
                search_error = f"Too many new video searches. Try again in {retry_minutes} minutes."
            else:
                try:
                    videos = search_videos(query)
                    store_cached_videos(query, videos)
                except YouTubeError as e:
                    search_error = str(e)
        return jsonify(
            {
                "configured": True,
                "videos": videos or [],
                "saved": saved,
                "searchError": search_error,
            }
        ), 200
    except Exception:
        logger.exception("Error loading topic videos")
        return jsonify({"error": "Failed to load videos for this topic."}), 500


@bp.route("/api/topics/<int:topic_id>/resources", methods=["POST"])
def save_resource(topic_id):
    """Save one of the topic's suggested videos. Only videos from its search results can be saved."""
    _, topic, err = owned_topic(topic_id)
    if err:
        return err
    data, err = get_json_body()
    if err:
        return err
    video_id, msg = validate_video_id(data.get("videoId"))
    if msg:
        return bad_request(msg)
    try:
        # Title and channel come from YouTube's own results, never from the request
        suggested = get_cached_videos(build_query(topic["topic_name"], topic["course_name"]), VIDEO_CACHE_TTL) or []
        video = next((v for v in suggested if v["videoId"] == video_id), None)
        if not video:
            return bad_request("This video is not among the topic's suggestions. Reload the videos and try again.")
        save_topic_resource(topic_id, video)
        return jsonify({"success": True, "saved": [serialize_resource(r) for r in get_topic_resources(topic_id)]}), 201
    except Exception:
        logger.exception("Error saving resource")
        return jsonify({"error": "Failed to save the video."}), 500


@bp.route("/api/topics/<int:topic_id>/resources/<video_id>", methods=["DELETE"])
def remove_resource(topic_id, video_id):
    _, _, err = owned_topic(topic_id)
    if err:
        return err
    video_id, msg = validate_video_id(video_id)
    if msg:
        return bad_request(msg)
    try:
        if not delete_topic_resource(topic_id, video_id):
            return jsonify({"error": "That video is not saved to this topic."}), 404
        return jsonify({"success": True, "saved": [serialize_resource(r) for r in get_topic_resources(topic_id)]}), 200
    except Exception:
        logger.exception("Error removing resource")
        return jsonify({"error": "Failed to remove the video."}), 500
