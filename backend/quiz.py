"""
Diagnostic topic quizzes (SRS FR-34, proposal 11.1 "initial quiz results").

A student writes short multiple-choice questions for a topic and takes them
as a quiz. The server marks every attempt, so a score can never come from the
browser, and suggests a readiness state from the score. The student may
accept the suggestion or keep the current state.

The rules are fixed in the configuration block below and need no AI or
machine learning, so every suggestion can be checked by hand.
"""

# ---------------------------------------------------------------------------
# Configuration: change the rules here; nothing else needs editing.
# ---------------------------------------------------------------------------

# Lowest score (percent) for each suggested readiness, best first
SCORE_BANDS = (
    (80, "Currently Performing Well"),
    (60, "Improving"),
    (0, "Needs Practice"),
)

# A weak score on a topic the student had already reached one of these states
# means the topic is slipping, so revision is suggested instead of practice
EARLIER_GOOD_STATES = ("Currently Performing Well", "Improving")
SLIPPING_STATE = "Needs Revision"

MAX_QUESTIONS_PER_TOPIC = 10  # an initial diagnostic, not a full quiz bank (FYP-II)
MIN_OPTIONS = 2
MAX_OPTIONS = 4


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def score_attempt(questions, answers):
    """
    Mark an attempt.

    ``questions`` are dicts with ``id``, ``options`` and ``correct_index``.
    ``answers`` maps question id to the chosen option index; a question left
    out or answered with None counts as wrong.
    Returns ``{"correct", "total", "percent", "results"}``.
    """
    results = []
    for q in questions:
        chosen = answers.get(q["id"])
        results.append(
            {
                "question_id": q["id"],
                "chosen": chosen,
                "correct_index": q["correct_index"],
                "is_correct": chosen == q["correct_index"],
            }
        )
    total = len(results)
    correct = sum(r["is_correct"] for r in results)
    percent = round(100 * correct / total) if total else 0
    return {"correct": correct, "total": total, "percent": percent, "results": results}


def suggest_readiness(percent, current_state):
    """The readiness state a quiz score suggests, given the topic's current state."""
    for minimum, state in SCORE_BANDS:
        if percent >= minimum:
            suggestion = state
            break
    if suggestion == "Needs Practice" and current_state in EARLIER_GOOD_STATES:
        return SLIPPING_STATE
    return suggestion


def suggestion_reason(percent, current_state, suggestion):
    """One plain sentence explaining the suggestion (shown with the evidence)."""
    if suggestion == SLIPPING_STATE:
        return f"You scored {percent}% on a topic marked {current_state}, so it may need revision."
    for minimum, state in SCORE_BANDS:
        if state == suggestion:
            if minimum == 0:
                return f"You scored {percent}%, below {SCORE_BANDS[-2][0]}%, so more practice will help."
            return f"You scored {percent}%, which is {minimum}% or more."
    return f"You scored {percent}%."
