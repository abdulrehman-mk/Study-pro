"""Program, course and topic suggestions from the built-in catalog."""

from flask import Blueprint, jsonify, request

from catalog import (
    COMMON_PROGRAMS,
    get_suggested_courses_for_program,
    get_suggested_topics_for_course,
)
from routes.common import (
    get_current_student,
)
from validators import (
    clean_query_param,
)

bp = Blueprint("suggestions", __name__)


@bp.route("/api/suggestions/programs", methods=["GET"])
def list_program_suggestions():
    """Retrieve the curated list of degree programs."""
    return jsonify({"success": True, "programs": COMMON_PROGRAMS}), 200


@bp.route("/api/suggestions/courses", methods=["GET"])
def list_course_suggestions():
    """
    Retrieve suggested courses based on a degree program.
    If 'program' query parameter is omitted, defaults to the authenticated student's program.
    """
    program = clean_query_param(request.args.get("program"))
    if not program:
        student, _ = get_current_student()
        if student:
            program = student.get("academic_program")

    suggestions = get_suggested_courses_for_program(program)
    return jsonify({"success": True, "program": program or "", "suggestions": suggestions}), 200


@bp.route("/api/suggestions/topics", methods=["GET"])
def list_topic_suggestions():
    """Retrieve suggested topics based on a course name."""
    course_name = clean_query_param(request.args.get("course", ""))
    suggestions = get_suggested_topics_for_course(course_name)
    return jsonify({"success": True, "course": course_name, "suggestions": suggestions}), 200
