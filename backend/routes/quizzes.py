"""Diagnostic quizzes: questions, attempts and readiness suggestions."""

import logging

from flask import Blueprint, jsonify

from db import (
    create_quiz_question,
    delete_quiz_question,
    get_quiz_attempts,
    get_quiz_questions,
    record_quiz_attempt,
    update_quiz_question,
)
from quiz import (
    MAX_OPTIONS,
    MAX_QUESTIONS_PER_TOPIC,
    MIN_OPTIONS,
    score_attempt,
    suggest_readiness,
    suggestion_reason,
)
from routes.common import (
    bad_request,
    get_json_body,
    iso,
    owned_topic,
)
from validators import (
    is_valid_db_id,
    validate_quiz_answers,
    validate_quiz_question,
)

logger = logging.getLogger(__name__)
bp = Blueprint("quizzes", __name__)


def serialize_question(q):
    return {
        "id": q["id"],
        "question": q["question"],
        "options": q["options"],
        "correctIndex": q["correct_index"],
        "explanation": q["explanation"],
    }


def serialize_attempt(a):
    return {
        "id": a["id"],
        "correct": a["correct"],
        "total": a["total"],
        "scorePercent": a["score_percent"],
        "suggestedReadiness": a["suggested_readiness"],
        "takenAt": iso(a["taken_at"]),
    }


def quiz_response(topic_id, status=200, **extra):
    return jsonify(
        {
            "success": True,
            "questions": [serialize_question(q) for q in get_quiz_questions(topic_id)],
            # Only the latest result is shown: a full attempt history is FYP-II
            "latestAttempt": next((serialize_attempt(a) for a in get_quiz_attempts(topic_id, limit=1)), None),
            "limits": {"maxQuestions": MAX_QUESTIONS_PER_TOPIC, "minOptions": MIN_OPTIONS, "maxOptions": MAX_OPTIONS},
            **extra,
        }
    ), status


@bp.route("/api/topics/<int:topic_id>/quiz", methods=["GET"])
def topic_quiz(topic_id):
    """The topic's questions (with answers: the student wrote them) and recent attempts."""
    _, _, err = owned_topic(topic_id)
    if err:
        return err
    try:
        return quiz_response(topic_id)
    except Exception:
        logger.exception("Error loading quiz")
        return jsonify({"error": "Failed to load the quiz."}), 500


@bp.route("/api/topics/<int:topic_id>/quiz/questions", methods=["POST"])
def add_quiz_question(topic_id):
    _, _, err = owned_topic(topic_id)
    if err:
        return err
    data, err = get_json_body()
    if err:
        return err
    question, msg = validate_quiz_question(data, MIN_OPTIONS, MAX_OPTIONS)
    if msg:
        return bad_request(msg)
    try:
        _, error_msg = create_quiz_question(topic_id, question, MAX_QUESTIONS_PER_TOPIC)
        if error_msg:
            return bad_request(error_msg)
        return quiz_response(topic_id, 201)
    except Exception:
        logger.exception("Error adding quiz question")
        return jsonify({"error": "Failed to save the question."}), 500


@bp.route("/api/topics/<int:topic_id>/quiz/questions/<int:question_id>", methods=["PUT"])
def edit_quiz_question(topic_id, question_id):
    _, _, err = owned_topic(topic_id)
    if err:
        return err
    if not is_valid_db_id(question_id):
        return jsonify({"error": "Question not found."}), 404
    data, err = get_json_body()
    if err:
        return err
    question, msg = validate_quiz_question(data, MIN_OPTIONS, MAX_OPTIONS)
    if msg:
        return bad_request(msg)
    try:
        if not update_quiz_question(topic_id, question_id, question):
            return jsonify({"error": "Question not found."}), 404
        return quiz_response(topic_id)
    except Exception:
        logger.exception("Error updating quiz question")
        return jsonify({"error": "Failed to update the question."}), 500


@bp.route("/api/topics/<int:topic_id>/quiz/questions/<int:question_id>", methods=["DELETE"])
def remove_quiz_question(topic_id, question_id):
    _, _, err = owned_topic(topic_id)
    if err:
        return err
    if not is_valid_db_id(question_id):
        return jsonify({"error": "Question not found."}), 404
    try:
        if not delete_quiz_question(topic_id, question_id):
            return jsonify({"error": "Question not found."}), 404
        return quiz_response(topic_id)
    except Exception:
        logger.exception("Error deleting quiz question")
        return jsonify({"error": "Failed to delete the question."}), 500


@bp.route("/api/topics/<int:topic_id>/quiz/attempts", methods=["POST"])
def submit_quiz(topic_id):
    """Mark an attempt on the server and suggest a readiness state with its evidence (FR-34)."""
    _, topic, err = owned_topic(topic_id)
    if err:
        return err
    data, err = get_json_body()
    if err:
        return err
    try:
        questions = get_quiz_questions(topic_id)
        if not questions:
            return bad_request("Add at least one question before taking the quiz.")
        answers, msg = validate_quiz_answers(data.get("answers"), {q["id"] for q in questions})
        if msg:
            return bad_request(msg)

        marked = score_attempt(questions, answers)
        current = topic["readiness_status"]
        suggestion = suggest_readiness(marked["percent"], current)
        attempt = record_quiz_attempt(topic_id, marked, suggestion)
        explanations = {q["id"]: q["explanation"] for q in questions}
        return quiz_response(
            topic_id,
            201,
            result={
                **serialize_attempt(attempt),
                "currentReadiness": current,
                "reason": suggestion_reason(marked["percent"], current, suggestion),
                "results": [
                    {
                        "questionId": r["question_id"],
                        "chosen": r["chosen"],
                        "correctIndex": r["correct_index"],
                        "isCorrect": r["is_correct"],
                        "explanation": explanations[r["question_id"]],
                    }
                    for r in marked["results"]
                ],
            },
        )
    except Exception:
        logger.exception("Error marking quiz")
        return jsonify({"error": "Failed to mark the quiz."}), 500
