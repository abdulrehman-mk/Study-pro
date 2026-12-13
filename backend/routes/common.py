"""Request helpers, sign-in checks and JSON serializers shared by every blueprint."""

import os

from flask import jsonify, request

from db import (
    get_student_by_token,
    get_topic_context,
)
from validators import (
    clean_ip,
    is_valid_db_id,
    is_valid_session_token,
    require_string,
)

# Only trust X-Forwarded-For when explicitly running behind a reverse proxy;
# otherwise any client could spoof it to bypass the IP rate limits.
TRUST_PROXY = os.getenv("TRUST_PROXY", "false").strip().lower() in ("1", "true", "yes")


def get_json_body():
    """
    Parse the request body as a JSON object.
    Returns (dict, error_response). An empty body is treated as {} so that
    field-level validation can report which fields are missing.
    """
    if not request.get_data(cache=True):
        return {}, None
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return None, (jsonify({"error": "Request body must be a valid JSON object."}), 400)
    return data, None


def read_fields(data, spec):
    """
    Read several string fields at once. ``spec`` is a list of
    (json_key, label, required). Returns (values_dict, error_response).
    """
    values = {}
    for key, label, required in spec:
        value, err = require_string(data, key, label, required)
        if err:
            return None, (jsonify({"error": err}), 400)
        values[key] = value
    return values, None


def bad_request(message):
    return jsonify({"error": message}), 400


def get_client_ip():
    """Client IP, honouring X-Forwarded-For only when TRUST_PROXY is enabled."""
    if TRUST_PROXY:
        forwarded_for = request.headers.get("X-Forwarded-For", "")
        candidate = clean_ip(forwarded_for.split(",")[0]) if forwarded_for else None
        if candidate:
            return candidate
    return clean_ip(request.remote_addr) or "127.0.0.1"


def iso(value):
    return value.isoformat() if value else None


def serialize_topic(t):
    return {
        "id": t["id"],
        "courseId": t["course_id"],
        "topicName": t["topic_name"],
        "confidence": t["confidence"],
        "importance": t["importance"],
        "readinessStatus": t["readiness_status"],
        "latestQuizScore": t.get("latest_quiz_score"),
        "createdAt": iso(t["created_at"]),
    }


def serialize_student(s):
    return {
        "id": s["id"],
        "fullName": s["full_name"],
        "email": s["email"],
        "academicProgram": s["academic_program"],
        "role": s["role"],
        "createdAt": iso(s.get("created_at")),
    }


def serialize_deadline(d):
    return {
        "id": d["id"],
        "courseId": d["course_id"],
        "title": d["title"],
        "dueDate": iso(d["due_date"]),
    }


def serialize_course(c, topics=(), deadlines=None):
    return {
        "id": c["id"],
        "studentId": c["student_id"],
        "courseName": c["course_name"],
        "courseCode": c["course_code"],
        "examDate": iso(c["exam_date"]),
        "description": c.get("description"),
        "creditHours": c.get("credit_hours"),
        "createdAt": iso(c["created_at"]),
        "topics": [serialize_topic(t) for t in topics],
        "deadlines": [serialize_deadline(d) for d in (deadlines if deadlines is not None else c.get("deadlines", []))],
    }


# Helper to extract and validate the authenticated student from Bearer token
def get_current_student():
    auth_header = request.headers.get("Authorization", "")
    if not auth_header or not auth_header.startswith("Bearer "):
        return None, None
    token = auth_header.split(" ", 1)[1].strip()
    # Reject malformed tokens without touching the database
    if not is_valid_session_token(token):
        return None, None
    student = get_student_by_token(token)
    return student, token


def require_student():
    """(student, None) for a signed-in request, otherwise (None, 401 response)."""
    student, _ = get_current_student()
    if not student:
        return None, (jsonify({"error": "Authentication required. Please log in."}), 401)
    return student, None


def require_admin():
    """Like require_student, but only admins pass; students get 403 (FR-18)."""
    student, err = require_student()
    if err:
        return None, err
    if student["role"] != "admin":
        return None, (jsonify({"error": "Only administrators can use this."}), 403)
    return student, None


def owned_topic(topic_id):
    """(student, topic context, None) for the signed-in owner, otherwise an error response."""
    student, err = require_student()
    if err:
        return None, None, err
    topic = get_topic_context(topic_id, student["id"]) if is_valid_db_id(topic_id) else None
    if not topic:
        return None, None, (jsonify({"error": "Topic not found or access denied."}), 404)
    return student, topic, None
