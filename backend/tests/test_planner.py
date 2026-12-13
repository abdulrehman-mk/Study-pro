"""Study plan generation (FR-44 to FR-47)."""

from datetime import date, timedelta

import pytest

from planner import build_plan, hours_needed

TODAY = date(2026, 12, 14)  # a Monday
EVERY_DAY = [2.0] * 7


def topic(tid, name, importance="Medium", readiness="Not Yet Assessed"):
    return {
        "id": tid,
        "topic_name": name,
        "importance": importance,
        "readiness_status": readiness,
        "confidence": None,
        "latest_quiz_score": None,
    }


def course(cid, name, exam_in=None, topics=()):
    return {
        "id": cid,
        "course_name": name,
        "exam_date": TODAY + timedelta(days=exam_in) if exam_in is not None else None,
        "topics": list(topics),
    }


def sessions_of(plan):
    return [(d["date"], s["topic"]["topic_name"], s["hours"]) for d in plan["days"] for s in d["sessions"]]


@pytest.mark.parametrize(
    "readiness, importance, hours",
    [
        ("Needs Practice", "High", 6.0),
        ("Needs Practice", None, 4.0),
        ("Currently Performing Well", "Low", 0.5),
        ("Improving", "Medium", 2.0),
    ],
)
def test_hours_needed(readiness, importance, hours):
    assert hours_needed(topic(1, "t", importance, readiness)) == hours


def test_never_exceeds_daily_hours():
    courses = [course(1, "OS", 10, [topic(i, f"T{i}", "High", "Needs Practice") for i in range(6)])]
    plan = build_plan(courses, [1.5, 3, 0, 2, 2.5, 4, 1], TODAY)
    for day in plan["days"]:
        assert sum(s["hours"] for s in day["sessions"]) <= day["available"]


def test_nothing_on_or_after_exam_day():
    exam_in = 4
    courses = [course(1, "OS", exam_in, [topic(1, "Deadlocks", "High", "Needs Practice")])]
    plan = build_plan(courses, EVERY_DAY, TODAY)
    exam = TODAY + timedelta(days=exam_in)
    assert all(d < exam for d, _, _ in sessions_of(plan))


def test_dated_course_short_on_time_comes_before_undated_topic():
    # OS needs 6.5 hours and has 8 study hours (Mon to Thu) before its Friday
    # exam: an undated topic must not take the hours OS needs
    start = TODAY - timedelta(days=1)  # Sunday, no study hours
    os_course = course(
        1,
        "OS",
        4,
        [topic(1, "Deadlocks", "High", "Needs Practice"), topic(2, "Paging", "Low", "Currently Performing Well")],
    )
    db_course = course(2, "DB", None, [topic(3, "Normalization")])
    plan = build_plan([os_course, db_course], [2, 2, 2, 2, 2, 0, 0], start)
    os_total = next(c for c in plan["courses"] if c["course"]["id"] == 1)
    assert os_total["scheduled"] == os_total["needed"]
    assert not any(w.startswith("OS") for w in plan["warnings"])


def test_warning_names_topics_that_do_not_fit():
    courses = [course(1, "OS", 2, [topic(1, "Deadlocks", "High", "Needs Practice")])]
    plan = build_plan(courses, [1] * 7, TODAY)
    assert any("Deadlocks" in w and "OS" in w for w in plan["warnings"])


def test_warns_when_no_study_hours():
    plan = build_plan([course(1, "OS", 10, [topic(1, "A")])], [None] * 7, TODAY)
    assert plan["scheduled"] == 0
    assert any("study hours" in w for w in plan["warnings"])


def test_passed_exam_is_left_out():
    plan = build_plan([course(1, "Old", -3, [topic(1, "A")])], EVERY_DAY, TODAY)
    assert sessions_of(plan) == []
    assert any("Old" in w and "passed" in w for w in plan["warnings"])


def test_plan_length():
    assert len(build_plan([], EVERY_DAY, TODAY)["days"]) == 14
    assert len(build_plan([course(1, "Far", 40, [topic(1, "A")])], EVERY_DAY, TODAY)["days"]) == 40
    assert len(build_plan([course(1, "Very far", 400, [topic(1, "A")])], EVERY_DAY, TODAY)["days"]) == 90


def test_one_session_per_topic_per_day_when_on_track():
    courses = [course(1, "OS", 30, [topic(1, "A", "High", "Needs Practice")])]
    plan = build_plan(courses, [4] * 7, TODAY)
    assert all(s["hours"] <= 1.0 for d in plan["days"] for s in d["sessions"])
