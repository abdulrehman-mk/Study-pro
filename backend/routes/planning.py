"""Study priorities, the weekly study plan and its sessions."""

import logging
from datetime import date, timedelta

from flask import Blueprint, jsonify

from db import (
    get_courses_with_topics,
    get_done_hours_by_topic,
    get_last_session_date,
    get_plan_generated_at,
    get_sessions,
    get_study_hours,
    replace_planned_sessions,
    set_session_status,
)
from planner import MAX_PLAN_DAYS, build_plan, hours_needed
from priority import rank_topics
from routes.common import (
    bad_request,
    get_current_student,
    get_json_body,
    iso,
    require_student,
    serialize_deadline,
    serialize_topic,
)
from validators import (
    is_valid_db_id,
    validate_session_status,
)

logger = logging.getLogger(__name__)
bp = Blueprint("planning", __name__)

# --- Study Prioritization ---


@bp.route("/api/priorities", methods=["GET"])
def list_priorities():
    """Every topic of the student with its High / Medium / Low priority and reasons, highest first."""
    student, _ = get_current_student()
    if not student:
        return jsonify({"error": "Authentication required. Please log in."}), 401

    try:
        ranked = rank_topics(get_courses_with_topics(student["id"]))
        return jsonify(
            {
                "success": True,
                "topics": [
                    {
                        **serialize_topic(item["topic"]),
                        "courseName": item["course"]["course_name"],
                        "courseCode": item["course"]["course_code"],
                        "examDate": iso(item["course"]["exam_date"]),
                        "priority": item["priority"]["level"],
                        "priorityScore": item["priority"]["score"],
                        "priorityReasons": item["priority"]["reasons"],
                        "priorityFactors": item["factors"],
                        "nextDeadline": next_deadline(item["course"]),
                    }
                    for item in ranked
                ],
            }
        ), 200
    except Exception:
        logger.exception("Error calculating priorities")
        return jsonify({"error": "Failed to calculate priorities."}), 500


def next_deadline(course, today=None):
    """The course's soonest deadline from today, serialized, or None."""
    today = today or date.today()
    upcoming = [d for d in course.get("deadlines", []) if d["due_date"] >= today]
    return serialize_deadline(upcoming[0]) if upcoming else None


def serialize_session(s):
    return {
        "id": s["id"],
        "topicId": s["topic_id"],
        "topicName": s["topic_name"],
        "courseId": s["course_id"],
        "courseName": s["course_name"],
        "courseCode": s["course_code"],
        "date": iso(s["session_date"]),
        "hours": float(s["hours"]),
        "status": s["status"],
    }


def plan_response(student, status=200, warnings=None):
    """
    The stored plan from the Monday of this week to its last session (at
    least two weeks), grouped by day, with this week's progress.
    """
    today = date.today()
    week_start = today - timedelta(days=today.weekday())
    bounds = get_last_session_date(student["id"])
    last = bounds["last"] if bounds and bounds["last"] else None
    end = max(week_start + timedelta(days=13), last or today)
    end = min(end, today + timedelta(days=MAX_PLAN_DAYS))
    hours = get_study_hours(student["id"])
    sessions = [serialize_session(s) for s in get_sessions(student["id"], week_start, end)]
    by_day = {}
    for sess in sessions:
        by_day.setdefault(sess["date"], []).append(sess)

    courses = get_courses_with_topics(student["id"])
    priorities = {
        item["topic"]["id"]: (item["priority"]["level"], item["priority"]["score"]) for item in rank_topics(courses)
    }
    for sess in sessions:
        level, score = priorities.get(sess["topicId"], (None, None))
        sess["priority"], sess["priorityScore"] = level, score

    days = []
    for offset in range((end - week_start).days + 1):
        day = week_start + timedelta(days=offset)
        days.append(
            {
                "date": iso(day),
                "availableHours": hours[day.weekday()] or 0,
                "sessions": by_day.get(iso(day), []),
            }
        )
    week_end = week_start + timedelta(days=6)
    this_week = [x for x in sessions if x["date"] <= iso(week_end)]
    generated_at = get_plan_generated_at(student["id"])
    return jsonify(
        {
            "success": True,
            "generatedAt": iso(generated_at),
            "start": iso(week_start),
            "end": iso(end),
            "today": iso(today),
            "warnings": warnings if warnings is not None else [],
            "week": week_progress(this_week),
            "courses": course_progress(courses, get_done_hours_by_topic(student["id"]), sessions, iso(today)),
            "days": days,
        }
    ), status


def course_progress(courses, done_hours, sessions, today):
    """
    Per course: hours its topics need (planner.hours_needed), hours studied
    in sessions marked done, and hours still planned from today on, for the
    overview's course progress.
    """
    planned = {}
    for sess in sessions:
        if sess["status"] == "planned" and sess["date"] >= today:
            planned[sess["courseId"]] = planned.get(sess["courseId"], 0) + sess["hours"]
    rows = []
    for course in courses:
        if not course["topics"]:
            continue
        needed = sum(hours_needed(t) for t in course["topics"])
        done = sum(done_hours.get(t["id"], 0.0) for t in course["topics"])
        rows.append(
            {
                "courseId": course["id"],
                "neededHours": needed,
                "doneHours": round(done, 1),
                "plannedHours": round(planned.get(course["id"], 0.0), 1),
            }
        )
    return rows


def week_progress(sessions):
    planned = sum(x["hours"] for x in sessions)
    done = sum(x["hours"] for x in sessions if x["status"] == "done")
    return {
        "sessions": len(sessions),
        "sessionsDone": sum(1 for x in sessions if x["status"] == "done"),
        "sessionsSkipped": sum(1 for x in sessions if x["status"] == "skipped"),
        "plannedHours": planned,
        "doneHours": done,
    }


def fresh_plan(student):
    """
    A plan built now from the student's data, counting hours already
    studied and today's sessions already marked done or skipped.
    """
    today = date.today()
    todays = [x for x in get_sessions(student["id"], today, today) if x["status"] != "planned"]
    return build_plan(
        get_courses_with_topics(student["id"]),
        get_study_hours(student["id"]),
        today=today,
        used_today=sum(float(x["hours"]) for x in todays),
        done_hours=get_done_hours_by_topic(student["id"]),
        busy_today={x["topic_id"] for x in todays},
    )


def current_plan_warnings(student):
    """Warnings a fresh plan would give, so the stored plan can show them too."""
    return fresh_plan(student)["warnings"]


@bp.route("/api/plan", methods=["GET"])
def study_plan():
    """The student's stored study sessions grouped by day, with this week's progress."""
    student, err = require_student()
    if err:
        return err
    try:
        return plan_response(student, warnings=current_plan_warnings(student))
    except Exception:
        logger.exception("Error loading study plan")
        return jsonify({"error": "Failed to load your study plan."}), 500


@bp.route("/api/plan/generate", methods=["POST"])
def generate_plan():
    """
    Build a plan from priorities, exam dates, deadlines and study hours
    (FR-45 to FR-47) and store its sessions. Sessions already marked done or
    skipped stay; only those still planned from today on are replaced.
    """
    student, err = require_student()
    if err:
        return err
    try:
        plan = fresh_plan(student)
        rows = [(sess["topic"]["id"], d["date"], sess["hours"]) for d in plan["days"] for sess in d["sessions"]]
        replace_planned_sessions(student["id"], plan["start"], rows)
        return plan_response(student, 201, warnings=plan["warnings"])
    except Exception:
        logger.exception("Error generating study plan")
        return jsonify({"error": "Failed to generate your study plan."}), 500


@bp.route("/api/sessions/<int:session_id>", methods=["PATCH"])
def update_session(session_id):
    """Mark one study session planned, done or skipped (basic session management)."""
    student, err = require_student()
    if err:
        return err
    if not is_valid_db_id(session_id):
        return jsonify({"error": "Session not found."}), 404
    data, err = get_json_body()
    if err:
        return err
    status, msg = validate_session_status(data.get("status"))
    if msg:
        return bad_request(msg)
    try:
        row = set_session_status(session_id, student["id"], status)
        if not row:
            return jsonify({"error": "Session not found."}), 404
        return jsonify({"success": True, "session": serialize_session(row)}), 200
    except Exception:
        logger.exception("Error updating session")
        return jsonify({"error": "Failed to update the session."}), 500
