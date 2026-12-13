"""
Study plan generator (SRS FR-45 to FR-47).

The plan fills each day's study hours with topic sessions:

1. Every topic needs a number of hours, from its readiness and importance.
2. Day by day, from today, topics are taken in priority order *as of that
   day*, so a topic climbs the list as its exam comes closer. A course whose
   remaining hours no longer fit in the study days left before its exam is
   served first, so a topic with no exam date never takes time that an
   upcoming exam needs.
3. A topic gets at most one session a day, of up to SESSION_HOURS, which
   spreads revision over several days instead of cramming. Only a topic
   that would otherwise run out of days before its exam gets a longer
   catch-up session, of up to CATCH_UP_HOURS.
4. A topic is never scheduled on or after its course's exam day.

Hours that cannot be fitted before an exam become a warning naming the
topics left short (FR-47). Like
priorities, the plan is rebuilt on every request, so it always follows the
latest topics, exam dates and study hours. Every number can be checked by
hand from the configuration below.
"""

from datetime import date, timedelta

from priority import course_deadlines, prioritize_topic

# ---------------------------------------------------------------------------
# Configuration: change the rules here; nothing else needs editing.
# ---------------------------------------------------------------------------

# Hours a topic needs, from its readiness ...
READINESS_HOURS = {
    "Needs Practice": 4.0,
    "Needs Revision": 3.0,
    "Not Yet Assessed": 2.0,
    "Improving": 2.0,
    "Currently Performing Well": 1.0,
}
# ... scaled by its importance (no importance set counts as Medium)
IMPORTANCE_FACTOR = {"High": 1.5, "Medium": 1.0, "Low": 0.5}

SESSION_HOURS = 1.0  # usual longest session for one topic on one day
CATCH_UP_HOURS = 2.0  # longest session for a topic falling behind its exam
STEP_HOURS = 0.5  # sessions and needs are whole multiples of this

DEFAULT_PLAN_DAYS = 14  # plan length when no exam is further away
MAX_PLAN_DAYS = 90  # never plan further ahead than this


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _round_down(hours):
    return int(hours / STEP_HOURS) * STEP_HOURS


def hours_needed(topic):
    """Hours of study a topic needs, at least one step."""
    base = READINESS_HOURS.get(topic["readiness_status"], READINESS_HOURS["Not Yet Assessed"])
    factor = IMPORTANCE_FACTOR.get(topic["importance"], IMPORTANCE_FACTOR["Medium"])
    return max(STEP_HOURS, _round_down(base * factor + STEP_HOURS / 2))


def _hours_after(day, exam, week):
    """Study hours on the days after ``day`` and before ``exam``."""
    return sum(week[(day + timedelta(days=k)).weekday()] for k in range(1, (exam - day).days))


def _hours_text(hours):
    return f"{hours:g} {'hour' if hours == 1 else 'hours'}"


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def build_plan(courses, week_hours, today=None, used_today=0.0, done_hours=None, busy_today=()):
    """
    A day-by-day plan.

    ``courses`` come from db.get_courses_with_topics; ``week_hours`` from
    db.get_study_hours (seven values, Monday first, None for a day not set).
    ``used_today`` is time already spent or given up today (sessions marked
    done or skipped), which is taken off today's study hours. ``done_hours``
    maps topic id to hours already studied in sessions marked done, which
    are taken off what the topic still needs; topics in ``busy_today``
    already had a session today and get no second one.
    Returns a dict with ``days`` (each with its sessions), per-course totals
    and ``warnings``.
    """
    today = today or date.today()
    week = [h or 0.0 for h in week_hours]
    done_hours = done_hours or {}

    # Topics of courses whose exam already passed are left out
    items, passed = [], []
    for course in courses:
        exam = course["exam_date"]
        if exam is not None and exam < today:
            if course["topics"]:
                passed.append(course["course_name"])
            continue
        for topic in course["topics"]:
            needed = hours_needed(topic)
            items.append(
                {
                    "course": course,
                    "topic": topic,
                    "needed": needed,
                    "remaining": max(0.0, needed - done_hours.get(topic["id"], 0.0)),
                }
            )

    upcoming = [c["exam_date"] for c in courses if c["exam_date"] and c["exam_date"] >= today]
    last_exam_in = max(((d - today).days for d in upcoming), default=0)
    plan_days = min(MAX_PLAN_DAYS, max(DEFAULT_PLAN_DAYS, last_exam_in))

    days = []
    for offset in range(plan_days):
        day = today + timedelta(days=offset)
        available = week[day.weekday()]
        left = max(0.0, available - used_today) if offset == 0 else available

        # Topics still needing time whose exam is after this day, by
        # priority as of this day
        open_items = [
            it
            for it in items
            if it["remaining"] > 0
            and (it["course"]["exam_date"] is None or day < it["course"]["exam_date"])
            and not (offset == 0 and it["topic"]["id"] in busy_today)
        ]
        for it in open_items:
            it["priority"] = prioritize_topic(
                it["topic"], it["course"]["exam_date"], day, course_deadlines(it["course"])
            )

        # Courses that must use today: what is left will not fit in the
        # study hours between tomorrow and the exam
        left_by_course = {}
        for it in open_items:
            if it["course"]["exam_date"] is not None:
                key = id(it["course"])
                left_by_course[key] = left_by_course.get(key, 0) + it["remaining"]
        pressed = {
            id(it["course"])
            for it in open_items
            if it["course"]["exam_date"] is not None
            and left_by_course[id(it["course"])] > _hours_after(day, it["course"]["exam_date"], week)
        }

        def order(it, pressed=pressed):
            urgent = id(it["course"]) in pressed
            # Pressed courses first, sooner exam first; then by priority
            exam_rank = it["course"]["exam_date"].toordinal() if urgent else 0
            return (not urgent, exam_rank, -it["priority"]["score"], it["topic"]["topic_name"].lower())

        open_items.sort(key=order)

        sessions = []
        for it in open_items:
            exam = it["course"]["exam_date"]
            behind = exam is not None and (
                id(it["course"]) in pressed or it["remaining"] > (exam - day).days * SESSION_HOURS
            )
            longest = CATCH_UP_HOURS if behind else SESSION_HOURS
            hours = _round_down(min(longest, it["remaining"], left))
            if left <= 0:
                break
            if hours <= 0:
                continue
            it["remaining"] -= hours
            left -= hours
            sessions.append(
                {
                    "course": it["course"],
                    "topic": it["topic"],
                    "hours": hours,
                    "priority": it["priority"]["level"],
                    "score": it["priority"]["score"],
                }
            )
        days.append({"date": day, "available": available, "sessions": sessions})

    # Per-course totals and the warnings they lead to (FR-47)
    totals = []
    warnings = []
    if not any(week):
        warnings.append("Set your study hours on the Profile page to build a plan.")
    for course in courses:
        own = [it for it in items if it["course"] is course]
        if not own:
            continue
        needed = sum(it["needed"] for it in own)
        scheduled = needed - sum(it["remaining"] for it in own)
        totals.append({"course": course, "needed": needed, "scheduled": scheduled})
        if scheduled < needed and any(week):
            exam = course["exam_date"]
            if exam is None:
                warnings.append(
                    f"{course['course_name']}: {_hours_text(needed - scheduled)} did not fit in the next "
                    f"{plan_days} days. Add an exam date or more study hours."
                )
            elif exam == today:
                warnings.append(f"{course['course_name']}: the exam is today, so no sessions are planned.")
            else:
                short = ", ".join(
                    f"{it['topic']['topic_name']} ({_hours_text(it['remaining'])} short)"
                    for it in own
                    if it["remaining"] > 0
                )
                warnings.append(
                    f"{course['course_name']}: only {scheduled:g} of {_hours_text(needed)} fit "
                    f"before the exam on {exam.strftime('%d %b')}. Not fully planned: {short}. "
                    "Add study hours or start with the top topics."
                )
    if passed:
        warnings.append(f"Not planned because the exam date has passed: {', '.join(passed)}.")

    return {
        "start": today,
        "end": today + timedelta(days=plan_days - 1),
        "days": days,
        "courses": totals,
        "needed": sum(t["needed"] for t in totals),
        "scheduled": sum(t["scheduled"] for t in totals),
        "warnings": warnings,
    }
