"""Diagnostic quiz marking and readiness suggestions (FR-34)."""

import pytest

from quiz import score_attempt, suggest_readiness, suggestion_reason

QUESTIONS = [
    {"id": 1, "options": ["a", "b"], "correct_index": 0},
    {"id": 2, "options": ["a", "b", "c"], "correct_index": 2},
    {"id": 3, "options": ["a", "b"], "correct_index": 1},
    {"id": 4, "options": ["a", "b", "c", "d"], "correct_index": 3},
]


def test_all_correct():
    marked = score_attempt(QUESTIONS, {1: 0, 2: 2, 3: 1, 4: 3})
    assert (marked["correct"], marked["total"], marked["percent"]) == (4, 4, 100)
    assert all(r["is_correct"] for r in marked["results"])


def test_skipped_and_wrong_answers_count_as_wrong():
    marked = score_attempt(QUESTIONS, {1: 0, 2: 1, 3: None})
    assert (marked["correct"], marked["percent"]) == (1, 25)
    skipped = [r for r in marked["results"] if r["question_id"] == 4][0]
    assert skipped["chosen"] is None and not skipped["is_correct"]


def test_percent_is_rounded():
    marked = score_attempt(QUESTIONS[:3], {1: 0, 2: 2})
    assert marked["percent"] == 67


def test_no_questions_scores_zero():
    assert score_attempt([], {})["percent"] == 0


@pytest.mark.parametrize(
    "percent, current, expected",
    [
        (100, "Not Yet Assessed", "Currently Performing Well"),
        (80, "Needs Practice", "Currently Performing Well"),
        (79, "Not Yet Assessed", "Improving"),
        (60, "Needs Practice", "Improving"),
        (59, "Not Yet Assessed", "Needs Practice"),
        (0, "Needs Practice", "Needs Practice"),
        # A weak score on a topic that was going well means it is slipping
        (40, "Currently Performing Well", "Needs Revision"),
        (40, "Improving", "Needs Revision"),
        (40, "Needs Revision", "Needs Practice"),
    ],
)
def test_suggested_readiness(percent, current, expected):
    assert suggest_readiness(percent, current) == expected


def test_reason_mentions_score():
    for percent, current in ((90, "Not Yet Assessed"), (65, "Improving"), (30, "Not Yet Assessed"), (30, "Improving")):
        suggestion = suggest_readiness(percent, current)
        assert f"{percent}%" in suggestion_reason(percent, current, suggestion)
