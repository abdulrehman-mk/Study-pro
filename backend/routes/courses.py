"""Dashboard summary, courses and course deadlines."""

import logging

from flask import Blueprint, jsonify

from db import (
    course_exists_for_student,
    create_course,
    create_deadline,
    delete_course,
    delete_deadline,
    get_course_by_id,
    get_courses_with_topics,
    get_deadline,
    get_student_courses,
    get_student_topics_count,
    update_course,
    update_deadline,
)
from routes.common import (
    bad_request,
    get_current_student,
    get_json_body,
    read_fields,
    require_student,
    serialize_course,
    serialize_deadline,
)
from validators import (
    is_valid_db_id,
    require_string,
    validate_course_code,
    validate_course_description,
    validate_course_name,
    validate_credit_hours,
    validate_deadline_title,
    validate_due_date,
    validate_exam_date,
)

logger = logging.getLogger(__name__)
bp = Blueprint("courses", __name__)

# --- Dashboard summary ---


@bp.route("/api/dashboard/summary", methods=["GET"])
def dashboard_summary():
    """Return summary analytics for the student dashboard."""
    student, _ = get_current_student()
    if not student:
        return jsonify({"error": "Authentication required. Please log in."}), 401

    try:
        courses = get_student_courses(student["id"])
        total_topics = get_student_topics_count(student["id"])
        return jsonify(
            {
                "success": True,
                "degreeProgram": student["academic_program"],
                "totalCourses": len(courses),
                "totalTopics": total_topics,
            }
        ), 200
    except Exception:
        logger.exception("Error loading dashboard summary")
        return jsonify({"error": "Failed to load dashboard summary."}), 500


# --- Courses ---


@bp.route("/api/courses", methods=["GET"])
def list_courses():
    """Retrieve all courses for the authenticated student, including embedded topics."""
    student, _ = get_current_student()
    if not student:
        return jsonify({"error": "Authentication required. Please log in."}), 401

    try:
        courses = get_courses_with_topics(student["id"])
        return jsonify(
            {"success": True, "courses": [serialize_course(c, c["topics"], c["deadlines"]) for c in courses]}
        ), 200
    except Exception:
        logger.exception("Error fetching courses")
        return jsonify({"error": "Failed to retrieve courses."}), 500


def read_course_details(data):
    """Optional description and credit hours of a course: ({field: value}, error response)."""
    description, err = require_string(data, "description", "Description", required=False)
    if err:
        return None, bad_request(err)
    description, msg = validate_course_description(description)
    if msg:
        return None, bad_request(msg)
    credit_hours, msg = validate_credit_hours(data.get("creditHours"))
    if msg:
        return None, bad_request(msg)
    return {"description": description, "credit_hours": credit_hours}, None


@bp.route("/api/courses", methods=["POST"])
def add_course():
    """Add a new course for the authenticated student with duplicate check."""
    student, _ = get_current_student()
    if not student:
        return jsonify({"error": "Authentication required. Please log in."}), 401

    data, err = get_json_body()
    if err:
        return err
    fields, err = read_fields(
        data,
        [
            ("courseName", "Course Name", True),
            ("courseCode", "Course Code", False),
            ("examDate", "Exam Date", False),
        ],
    )
    if err:
        return err

    course_name, msg = validate_course_name(fields["courseName"])
    if msg:
        return bad_request(msg)
    course_code, msg = validate_course_code(fields["courseCode"])
    if msg:
        return bad_request(msg)
    exam_date, msg = validate_exam_date(fields["examDate"])
    if msg:
        return bad_request(msg)
    extra, err = read_course_details(data)
    if err:
        return err

    try:
        # Prevent duplicate course names for the same student
        if course_exists_for_student(student["id"], course_name):
            return jsonify({"error": "You already have a course with this name."}), 400

        course = create_course(
            student_id=student["id"], course_name=course_name, course_code=course_code, exam_date=exam_date, **extra
        )
        return jsonify(
            {"success": True, "message": "Course created successfully.", "course": serialize_course(course)}
        ), 201
    except Exception:
        logger.exception("Error creating course")
        return jsonify({"error": "Failed to create course."}), 500


@bp.route("/api/courses/<int:course_id>", methods=["PUT"])
def edit_course(course_id):
    """Edit an existing course belonging to the authenticated student with duplicate check."""
    student, _ = get_current_student()
    if not student:
        return jsonify({"error": "Authentication required. Please log in."}), 401
    if not is_valid_db_id(course_id):
        return jsonify({"error": "Course not found or access denied."}), 404

    data, err = get_json_body()
    if err:
        return err
    fields, err = read_fields(
        data,
        [
            ("courseName", "Course Name", True),
            ("courseCode", "Course Code", False),
            ("examDate", "Exam Date", False),
        ],
    )
    if err:
        return err

    course_name, msg = validate_course_name(fields["courseName"])
    if msg:
        return bad_request(msg)
    course_code, msg = validate_course_code(fields["courseCode"])
    if msg:
        return bad_request(msg)
    extra, err = read_course_details(data)
    if err:
        return err

    try:
        existing = get_course_by_id(course_id, student["id"])
        if not existing:
            return jsonify({"error": "Course not found or access denied."}), 404

        # A passed exam date may be kept unchanged; a new one must be upcoming
        exam_date, msg = validate_exam_date(fields["examDate"], current=existing["exam_date"])
        if msg:
            return bad_request(msg)

        # Prevent duplicate course names for the same student
        if course_exists_for_student(student["id"], course_name, exclude_id=course_id):
            return jsonify({"error": "You already have a course with this name."}), 400

        updated_course = update_course(
            course_id=course_id,
            student_id=student["id"],
            course_name=course_name,
            course_code=course_code,
            exam_date=exam_date,
            **extra,
        )
        if not updated_course:
            return jsonify({"error": "Course not found or access denied."}), 404

        return jsonify(
            {"success": True, "message": "Course updated successfully.", "course": serialize_course(updated_course)}
        ), 200
    except Exception:
        logger.exception("Error updating course")
        return jsonify({"error": "Failed to update course."}), 500


@bp.route("/api/courses/<int:course_id>", methods=["DELETE"])
def remove_course(course_id):
    """Delete a course belonging to the authenticated student."""
    student, _ = get_current_student()
    if not student:
        return jsonify({"error": "Authentication required. Please log in."}), 401
    if not is_valid_db_id(course_id):
        return jsonify({"error": "Course not found or access denied."}), 404

    try:
        deleted = delete_course(course_id=course_id, student_id=student["id"])
        if not deleted:
            return jsonify({"error": "Course not found or access denied."}), 404

        return jsonify({"success": True, "message": "Course deleted successfully."}), 200
    except Exception:
        logger.exception("Error deleting course")
        return jsonify({"error": "Failed to delete course."}), 500


# --- Deadlines ---


def read_deadline(data, current=None):
    title, err = require_string(data, "title", "Deadline title")
    if err:
        return None, bad_request(err)
    title, msg = validate_deadline_title(title)
    if msg:
        return None, bad_request(msg)
    due, err = require_string(data, "dueDate", "Due date")
    if err:
        return None, bad_request(err)
    due, msg = validate_due_date(due, current=current)
    if msg:
        return None, bad_request(msg)
    return (title, due), None


@bp.route("/api/courses/<int:course_id>/deadlines", methods=["POST"])
def add_deadline(course_id):
    student, err = require_student()
    if err:
        return err
    if not is_valid_db_id(course_id):
        return jsonify({"error": "Course not found or access denied."}), 404
    data, err = get_json_body()
    if err:
        return err
    values, err = read_deadline(data)
    if err:
        return err
    try:
        row = create_deadline(course_id, student["id"], *values)
        if not row:
            return jsonify({"error": "Course not found or access denied."}), 404
        return jsonify({"success": True, "deadline": serialize_deadline(row)}), 201
    except Exception:
        logger.exception("Error adding deadline")
        return jsonify({"error": "Failed to add the deadline."}), 500


@bp.route("/api/deadlines/<int:deadline_id>", methods=["PUT"])
def edit_deadline(deadline_id):
    student, err = require_student()
    if err:
        return err
    if not is_valid_db_id(deadline_id):
        return jsonify({"error": "Deadline not found."}), 404
    data, err = get_json_body()
    if err:
        return err
    try:
        existing = get_deadline(deadline_id, student["id"])
        if not existing:
            return jsonify({"error": "Deadline not found."}), 404
        values, err = read_deadline(data, current=existing["due_date"])
        if err:
            return err
        row = update_deadline(deadline_id, student["id"], *values)
        return jsonify({"success": True, "deadline": serialize_deadline(row)}), 200
    except Exception:
        logger.exception("Error updating deadline")
        return jsonify({"error": "Failed to update the deadline."}), 500


@bp.route("/api/deadlines/<int:deadline_id>", methods=["DELETE"])
def remove_deadline(deadline_id):
    student, err = require_student()
    if err:
        return err
    if not is_valid_db_id(deadline_id):
        return jsonify({"error": "Deadline not found."}), 404
    try:
        if not delete_deadline(deadline_id, student["id"]):
            return jsonify({"error": "Deadline not found."}), 404
        return jsonify({"success": True}), 200
    except Exception:
        logger.exception("Error deleting deadline")
        return jsonify({"error": "Failed to delete the deadline."}), 500
