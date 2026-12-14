"""Topics: add, edit, delete, reorder, readiness and history."""

import logging

from flask import Blueprint, jsonify

from db import (
    create_topic,
    delete_topic,
    get_course_topics,
    get_topic_history,
    reorder_topics,
    set_topic_readiness,
    update_topic,
)
from routes.common import (
    bad_request,
    get_current_student,
    get_json_body,
    iso,
    owned_topic,
    read_fields,
    require_student,
    serialize_topic,
)
from validators import (
    is_valid_db_id,
    validate_confidence,
    validate_id_list,
    validate_importance,
    validate_readiness,
    validate_topic_name,
)

logger = logging.getLogger(__name__)
bp = Blueprint("topics", __name__)


@bp.route("/api/courses/<int:course_id>/topics", methods=["GET"])
def list_topics(course_id):
    """Retrieve all topics under a course owned by the student."""
    student, _ = get_current_student()
    if not student:
        return jsonify({"error": "Authentication required. Please log in."}), 401
    if not is_valid_db_id(course_id):
        return jsonify({"error": "Course not found or access denied."}), 404

    try:
        topics = get_course_topics(course_id, student["id"])
        if topics is None:
            return jsonify({"error": "Course not found or access denied."}), 404

        topics_list = [serialize_topic(t) for t in topics]
        return jsonify({"success": True, "topics": topics_list}), 200
    except Exception:
        logger.exception("Error fetching topics")
        return jsonify({"error": "Failed to retrieve topics."}), 500


@bp.route("/api/courses/<int:course_id>/topics", methods=["POST"])
def add_topic(course_id):
    """Add a new topic to a course owned by the student."""
    student, _ = get_current_student()
    if not student:
        return jsonify({"error": "Authentication required. Please log in."}), 401
    if not is_valid_db_id(course_id):
        return jsonify({"error": "Course not found or access denied."}), 404

    data, err = get_json_body()
    if err:
        return err
    fields, err = read_fields(data, [("topicName", "Topic Name", True)])
    if err:
        return err

    topic_name, msg = validate_topic_name(fields["topicName"])
    if msg:
        return bad_request(msg)
    confidence, msg = validate_confidence(data.get("confidence"))
    if msg:
        return bad_request(msg)
    importance, msg = validate_importance(data.get("importance"))
    if msg:
        return bad_request(msg)
    readiness_status, msg = validate_readiness(data.get("readinessStatus"))
    if msg:
        return bad_request(msg)

    try:
        topic, error_msg = create_topic(
            course_id=course_id,
            student_id=student["id"],
            topic_name=topic_name,
            confidence=confidence,
            importance=importance,
            readiness_status=readiness_status,
        )
        if error_msg:
            status_code = 404 if "not found" in error_msg.lower() else 400
            return jsonify({"error": error_msg}), status_code

        return jsonify({"success": True, "message": "Topic added successfully.", "topic": serialize_topic(topic)}), 201
    except Exception:
        logger.exception("Error adding topic")
        return jsonify({"error": "Failed to add topic."}), 500


@bp.route("/api/topics/<int:topic_id>", methods=["PUT"])
def edit_topic(topic_id):
    """Update an existing topic owned by the student."""
    student, _ = get_current_student()
    if not student:
        return jsonify({"error": "Authentication required. Please log in."}), 401
    if not is_valid_db_id(topic_id):
        return jsonify({"error": "Topic not found or access denied."}), 404

    data, err = get_json_body()
    if err:
        return err
    fields, err = read_fields(data, [("topicName", "Topic Name", True)])
    if err:
        return err

    topic_name, msg = validate_topic_name(fields["topicName"])
    if msg:
        return bad_request(msg)
    confidence, msg = validate_confidence(data.get("confidence"))
    if msg:
        return bad_request(msg)
    importance, msg = validate_importance(data.get("importance"))
    if msg:
        return bad_request(msg)
    readiness_status, msg = validate_readiness(data.get("readinessStatus"))
    if msg:
        return bad_request(msg)

    try:
        topic, error_msg = update_topic(
            topic_id=topic_id,
            student_id=student["id"],
            topic_name=topic_name,
            confidence=confidence,
            importance=importance,
            readiness_status=readiness_status,
        )
        if error_msg:
            status_code = 404 if "not found" in error_msg.lower() else 400
            return jsonify({"error": error_msg}), status_code

        return jsonify(
            {"success": True, "message": "Topic updated successfully.", "topic": serialize_topic(topic)}
        ), 200
    except Exception:
        logger.exception("Error updating topic")
        return jsonify({"error": "Failed to update topic."}), 500


@bp.route("/api/topics/<int:topic_id>/history", methods=["GET"])
def topic_history(topic_id):
    """Dated confidence and readiness records of one topic, oldest first (FR-36)."""
    student, err = require_student()
    if err:
        return err
    if not is_valid_db_id(topic_id):
        return jsonify({"error": "Topic not found or access denied."}), 404
    try:
        rows = get_topic_history(topic_id, student["id"])
        if rows is None:
            return jsonify({"error": "Topic not found or access denied."}), 404
        return jsonify(
            {
                "history": [
                    {
                        "confidence": r["confidence"],
                        "readinessStatus": r["readiness_status"],
                        "recordedAt": iso(r["recorded_at"]),
                    }
                    for r in rows
                ]
            }
        ), 200
    except Exception:
        logger.exception("Error loading topic history")
        return jsonify({"error": "Failed to load topic history."}), 500


@bp.route("/api/topics/<int:topic_id>/readiness", methods=["PUT"])
def change_readiness(topic_id):
    """Set only a topic's readiness, e.g. to accept a quiz suggestion."""
    student, _, err = owned_topic(topic_id)
    if err:
        return err
    data, err = get_json_body()
    if err:
        return err
    readiness, msg = validate_readiness(data.get("readinessStatus"))
    if msg:
        return bad_request(msg)
    try:
        topic = set_topic_readiness(topic_id, student["id"], readiness)
        if not topic:
            return jsonify({"error": "Topic not found or access denied."}), 404
        return jsonify({"success": True, "topic": serialize_topic(topic)}), 200
    except Exception:
        logger.exception("Error changing readiness")
        return jsonify({"error": "Failed to update readiness."}), 500


@bp.route("/api/courses/<int:course_id>/topics/order", methods=["PUT"])
def save_topic_order(course_id):
    """Save the order of a course's topics: {"topicIds": [...]} listing every topic once."""
    student, err = require_student()
    if err:
        return err
    if not is_valid_db_id(course_id):
        return jsonify({"error": "Course not found or access denied."}), 404
    data, err = get_json_body()
    if err:
        return err
    ids, msg = validate_id_list(data.get("topicIds"), "Topic order")
    if msg:
        return bad_request(msg)
    try:
        if not reorder_topics(course_id, student["id"], ids):
            return bad_request("The order must list every topic of this course exactly once.")
        return jsonify({"success": True}), 200
    except Exception:
        logger.exception("Error reordering topics")
        return jsonify({"error": "Failed to save the topic order."}), 500


@bp.route("/api/topics/<int:topic_id>", methods=["DELETE"])
def remove_topic(topic_id):
    """Delete a topic owned by the student."""
    student, _ = get_current_student()
    if not student:
        return jsonify({"error": "Authentication required. Please log in."}), 401
    if not is_valid_db_id(topic_id):
        return jsonify({"error": "Topic not found or access denied."}), 404

    try:
        deleted = delete_topic(topic_id=topic_id, student_id=student["id"])
        if not deleted:
            return jsonify({"error": "Topic not found or access denied."}), 404

        return jsonify({"success": True, "message": "Topic deleted successfully."}), 200
    except Exception:
        logger.exception("Error deleting topic")
        return jsonify({"error": "Failed to delete topic."}), 500
