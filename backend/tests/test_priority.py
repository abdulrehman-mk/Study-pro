"""Prioritization rules (FR-35, FR-37 to FR-43, NFR-24)."""

from datetime import date, timedelta

import pytest

import priority
from priority import THRESHOLDS, WEIGHTS, level_for, prioritize_topic, rank_topics

TODAY = date(2026, 12, 13)


def topic(name="Topic", importance=None, readiness="Not Yet Assessed", confidence=None, quiz=None):
    return {
        "topic_name": name,
        "importance": importance,
        "readiness_status": readiness,
        "confidence": confidence,
        "latest_quiz_score": quiz,
    }


def test_weights_sum_to_one():
    assert sum(WEIGHTS.values()) == pytest.approx(1.0)


@pytest.mark.parametrize(
    "score, level", [(100, "High"), (65, "High"), (64, "Medium"), (40, "Medium"), (39, "Low"), (0, "Low")]
)
def test_thresholds(score, level):
    assert THRESHOLDS == {"High": 65, "Medium": 40}
    assert level_for(score) == level


def test_weak_topic_with_exam_soon_is_high_with_reasons():
    p = prioritize_topic(
        topic(importance="High", readiness="Needs Practice", confidence="Low"), TODAY + timedelta(days=5), TODAY
    )
    assert p["level"] == "High"
    assert "Exam in 5 days" in p["reasons"]
    assert 1 <= len(p["reasons"]) <= 3


def test_strong_topic_without_exam_is_low():
    p = prioritize_topic(topic(importance="Low", readiness="Currently Performing Well", confidence="High"), None, TODAY)
    assert p["level"] == "Low"
    assert "No exam date entered" in p["reasons"]


def test_no_exam_date_still_ranked():
    p = prioritize_topic(topic(importance="High", readiness="Needs Practice"), None, TODAY)
    assert p["level"] in ("High", "Medium", "Low")
    assert p["score"] > 0
    assert "No exam date entered" in p["reasons"]


def test_unassessed_topic_is_not_treated_as_weak():
    # FR-35 and FR-39: performance unknown, so it is left out, not counted as weak
    unassessed = prioritize_topic(topic(importance="Medium"), None, TODAY)
    weak = prioritize_topic(topic(importance="Medium", readiness="Needs Practice"), None, TODAY)
    assert "Assessment recommended" in unassessed["reasons"]
    assert unassessed["score"] < weak["score"]


def test_topic_with_nothing_known_scores_zero():
    p = prioritize_topic(topic(), None, TODAY)
    assert p == {"level": "Low", "score": 0, "reasons": ["No exam date entered", "Assessment recommended"]}


def test_passed_exam_adds_no_urgency():
    p = prioritize_topic(topic(importance="Medium"), TODAY - timedelta(days=1), TODAY)
    assert "Exam date has passed" in p["reasons"]
    assert not any(r.startswith("Exam in") for r in p["reasons"])


@pytest.mark.parametrize("days, reason", [(0, "Exam today"), (1, "Exam tomorrow"), (12, "Exam in 12 days")])
def test_urgency_reason_wording(days, reason):
    p = prioritize_topic(topic(importance="High", readiness="Needs Practice"), TODAY + timedelta(days=days), TODAY)
    assert reason in p["reasons"]


def test_urgency_rises_as_exam_approaches():
    t = topic(importance="Medium", readiness="Improving")
    scores = [prioritize_topic(t, TODAY + timedelta(days=d), TODAY)["score"] for d in (50, 20, 5, 0)]
    assert scores == sorted(scores)
    assert scores[0] < scores[-1]


def test_exam_beyond_horizon_adds_no_urgency():
    far = prioritize_topic(
        topic(importance="Medium"), TODAY + timedelta(days=priority.URGENCY_HORIZON_DAYS + 10), TODAY
    )
    assert far["score"] == round(100 * WEIGHTS["importance"] * 0.6 / (WEIGHTS["importance"] + WEIGHTS["urgency"]))


def test_low_quiz_score_raises_priority_and_is_explained():
    base = topic(importance="Medium", readiness="Improving")
    without = prioritize_topic(base, None, TODAY)
    low = prioritize_topic({**base, "latest_quiz_score": 20}, None, TODAY)
    high = prioritize_topic({**base, "latest_quiz_score": 100}, None, TODAY)
    assert low["score"] > without["score"] > high["score"]
    assert "Latest quiz score 20%" in low["reasons"]


def test_quiz_counts_as_assessment():
    p = prioritize_topic(topic(importance="Medium", quiz=50), None, TODAY)
    assert "Assessment recommended" not in p["reasons"]


def test_score_is_weighted_average_of_known_factors():
    # urgency 1.0 (exam today), importance High 1.0, readiness Needs Practice 1.0 -> 100
    p = prioritize_topic(topic(importance="High", readiness="Needs Practice"), TODAY, TODAY)
    assert p["score"] == 100
    # confidence High (0) added with weight 0.10 out of 0.80 known
    p = prioritize_topic(topic(importance="High", readiness="Needs Practice", confidence="High"), TODAY, TODAY)
    known = WEIGHTS["urgency"] + WEIGHTS["importance"] + WEIGHTS["readiness"] + WEIGHTS["confidence"]
    assert p["score"] == round(100 * (known - WEIGHTS["confidence"]) / known)


def test_rank_orders_by_score_then_sooner_exam_then_name():
    soon = {"course_name": "A", "exam_date": TODAY + timedelta(days=3)}
    later = {"course_name": "B", "exam_date": TODAY + timedelta(days=30)}
    same = topic("Same", importance="High", readiness="Needs Practice")
    courses = [
        {**later, "topics": [same, topic("Strong", importance="Low", readiness="Currently Performing Well")]},
        {**soon, "topics": [same]},
    ]
    ranked = rank_topics(courses, TODAY)
    assert [r["course"]["course_name"] for r in ranked][:2] == ["A", "B"]
    assert ranked[-1]["topic"]["topic_name"] == "Strong"
    scores = [r["priority"]["score"] for r in ranked]
    assert scores == sorted(scores, reverse=True)
