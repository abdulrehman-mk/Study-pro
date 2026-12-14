"""Deadlines in prioritization, factor breakdown, stored-plan inputs and new validators."""

from datetime import date, timedelta

import pytest

from planner import build_plan
from priority import (
    DEADLINE_URGENCY_SHARE,
    URGENCY_HORIZON_DAYS,
    factor_breakdown,
    prioritize_topic,
    rank_topics,
)
from validators import (
    validate_course_description,
    validate_credit_hours,
    validate_deadline_title,
    validate_due_date,
    validate_id_list,
    validate_session_status,
)
from youtube_service import parse_duration

TODAY = date(2026, 12, 14)


def topic(tid=1, name="Topic", importance=None, readiness="Not Yet Assessed", confidence=None):
    return {
        "id": tid,
        "topic_name": name,
        "importance": importance,
        "readiness_status": readiness,
        "confidence": confidence,
        "latest_quiz_score": None,
    }


# --- Deadlines as an urgency source ---


def test_deadline_gives_urgency_when_no_exam_date():
    p = prioritize_topic(topic(importance="Medium"), None, TODAY, [("Lab report", TODAY + timedelta(days=3))])
    assert "Lab report due in 3 days" in p["reasons"]
    assert "No exam date entered" not in p["reasons"]


def test_deadline_counts_less_than_exam_on_same_day():
    day = TODAY + timedelta(days=6)
    p = prioritize_topic(topic(), day, TODAY, [("Quiz prep", day)])
    assert p["reasons"][0] == "Exam in 6 days"


def test_nearer_deadline_beats_far_exam():
    p = prioritize_topic(topic(), TODAY + timedelta(days=50), TODAY, [("Project", TODAY + timedelta(days=1))])
    assert p["reasons"][0] == "Project due tomorrow"
    expected = round(100 * DEADLINE_URGENCY_SHARE * (1 - 1 / URGENCY_HORIZON_DAYS))
    assert p["score"] == expected


def test_passed_deadline_is_ignored():
    p = prioritize_topic(topic(importance="High"), None, TODAY, [("Old", TODAY - timedelta(days=1))])
    assert "No exam date entered" in p["reasons"]


def test_factor_breakdown_points_add_up_to_score():
    t = topic(importance="High", readiness="Needs Practice", confidence="Low")
    exam = TODAY + timedelta(days=10)
    rows = factor_breakdown(t, exam, TODAY)
    p = prioritize_topic(t, exam, TODAY)
    assert round(sum(r["points"] for r in rows)) == p["score"]
    quiz = next(r for r in rows if r["factor"] == "quiz")
    assert quiz["known"] is False and quiz["points"] == 0


def test_rank_topics_uses_course_deadlines():
    courses = [
        {
            "id": 1,
            "course_name": "SE",
            "exam_date": None,
            "topics": [topic()],
            "deadlines": [{"title": "SRS", "due_date": TODAY + timedelta(days=2)}],
        }
    ]
    ranked = rank_topics(courses, TODAY)
    assert ranked[0]["priority"]["reasons"][0] == "SRS due in 2 days"
    assert ranked[0]["factors"][0]["factor"] == "urgency"


# --- Plan inputs from stored sessions ---


def plan_course(topics, exam_in=None):
    return [
        {
            "id": 1,
            "course_name": "OS",
            "exam_date": TODAY + timedelta(days=exam_in) if exam_in else None,
            "topics": topics,
            "deadlines": [],
        }
    ]


def test_done_hours_reduce_what_a_topic_still_needs():
    t = topic(1, "Paging", importance="Medium", readiness="Improving")  # needs 2 h
    plan = build_plan(plan_course([t]), [4.0] * 7, today=TODAY, done_hours={1: 1.5})
    planned = sum(s["hours"] for d in plan["days"] for s in d["sessions"])
    assert planned == pytest.approx(0.5)


def test_topic_studied_today_gets_no_second_session_today():
    a, b = topic(1, "A", importance="High"), topic(2, "B", importance="High")
    plan = build_plan(plan_course([a, b]), [4.0] * 7, today=TODAY, busy_today={1}, used_today=1.0)
    first_day = plan["days"][0]["sessions"]
    assert [s["topic"]["id"] for s in first_day] == [2]


def test_used_today_takes_time_off_today_only():
    plan = build_plan(
        plan_course([topic(1, "A", importance="High", readiness="Needs Practice")]),
        [2.0] * 7,
        today=TODAY,
        used_today=2.0,
    )
    assert plan["days"][0]["sessions"] == []
    assert plan["days"][1]["sessions"]


# --- Validators ---


@pytest.mark.parametrize(
    "value, ok", [(None, True), ("", True), (3, True), (0, False), (7, False), ("3", False), (True, False)]
)
def test_credit_hours(value, ok):
    assert (validate_credit_hours(value)[1] is None) == ok


def test_description_optional_and_bounded():
    assert validate_course_description("   ") == (None, None)
    assert validate_course_description("x" * 501)[1]
    assert validate_course_description("Processes and memory")[0] == "Processes and memory"


def test_deadline_fields():
    assert validate_deadline_title("A")[1]
    assert validate_deadline_title("Assignment 2")[0] == "Assignment 2"
    assert validate_due_date("")[1] == "Due date is required."
    assert validate_due_date("2020-01-01")[1] == "Due date cannot be in the past."
    old = date(2020, 1, 1)
    assert validate_due_date("2020-01-01", current=old) == (old, None)


def test_session_status_and_id_list():
    assert validate_session_status("done") == ("done", None)
    assert validate_session_status("finished")[1]
    assert validate_id_list([3, 1, 2]) == ([3, 1, 2], None)
    assert validate_id_list([1, 1])[1]
    assert validate_id_list([])[1]
    assert validate_id_list([True])[1]


@pytest.mark.parametrize(
    "raw, seconds",
    [("PT1H2M3S", 3723), ("PT14M", 840), ("PT45S", 45), ("P1DT2H", 93600), ("P0D", 0), ("", None), ("1 hour", None)],
)
def test_parse_duration(raw, seconds):
    assert parse_duration(raw) == seconds
