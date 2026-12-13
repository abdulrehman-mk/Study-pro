"""Student profile and weekly study hours."""

import logging

from flask import Blueprint, jsonify

from db import get_study_hours, set_study_hours, update_student_profile
from routes.common import (
    bad_request,
    get_json_body,
    read_fields,
    require_student,
    serialize_student,
)
from validators import (
    validate_academic_program,
    validate_full_name,
    validate_study_hours,
)

logger = logging.getLogger(__name__)
bp = Blueprint("profile", __name__)

# --- Profile (FR-20, FR-21) and study hours (FR-44) ---


@bp.route("/api/profile", methods=["GET"])
def get_profile():
    student, err = require_student()
    if err:
        return err
    try:
        return jsonify(
            {
                "student": serialize_student(student),
                "studyHours": get_study_hours(student["id"]),
            }
        ), 200
    except Exception:
        logger.exception("Error loading profile")
        return jsonify({"error": "Failed to load your profile."}), 500


@bp.route("/api/profile", methods=["PUT"])
def edit_profile():
    """Change name and degree program. Email changes are not offered: it is the sign-in identity."""
    student, err = require_student()
    if err:
        return err
    data, err = get_json_body()
    if err:
        return err
    fields, err = read_fields(
        data,
        [
            ("fullName", "Full name", True),
            ("academicProgram", "Academic program", True),
        ],
    )
    if err:
        return err
    full_name, msg = validate_full_name(fields["fullName"])
    if msg:
        return bad_request(msg)
    academic_program, msg = validate_academic_program(fields["academicProgram"])
    if msg:
        return bad_request(msg)

    try:
        updated = update_student_profile(student["id"], full_name, academic_program)
        return jsonify(
            {
                "success": True,
                "message": "Profile saved.",
                "student": serialize_student(updated),
            }
        ), 200
    except Exception:
        logger.exception("Error updating profile")
        return jsonify({"error": "Failed to save your profile."}), 500


@bp.route("/api/profile/study-hours", methods=["PUT"])
def edit_study_hours():
    student, err = require_student()
    if err:
        return err
    data, err = get_json_body()
    if err:
        return err
    week, msg = validate_study_hours(data.get("hours"))
    if msg:
        return bad_request(msg)
    try:
        set_study_hours(student["id"], week)
        return jsonify({"success": True, "message": "Study hours saved.", "studyHours": week}), 200
    except Exception:
        logger.exception("Error saving study hours")
        return jsonify({"error": "Failed to save study hours."}), 500
