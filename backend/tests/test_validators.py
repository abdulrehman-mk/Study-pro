"""Server-side input validation (FR-04 to FR-09, FR-28, FR-30, FR-44, NFR-08)."""

from datetime import date, timedelta

import pytest

from validators import (
    is_valid_db_id,
    is_valid_session_token,
    validate_course_code,
    validate_email,
    validate_exam_date,
    validate_full_name,
    validate_importance,
    validate_new_password,
    validate_quiz_answers,
    validate_quiz_question,
    validate_readiness,
    validate_signup_email,
    validate_study_hours,
    validate_topic_name,
)


def ok(result):
    value, error = result
    assert error is None, error
    return value


def rejected(result):
    value, error = result
    assert error, f"expected a rejection, got {value!r}"
    return error


@pytest.mark.parametrize("email", ["student@university.edu", "  Ali.Khan@szabist.edu.pk "])
def test_valid_emails_are_lowercased(email):
    assert ok(validate_email(email)) == email.strip().lower()


@pytest.mark.parametrize("email", ["", "plainaddress", "a@b", "a@@b.com", "x" * 65 + "@b.com"])
def test_invalid_emails(email):
    rejected(validate_email(email))


def test_password_policy():
    assert ok(validate_new_password("Strong#Pass1", "Strong#Pass1")) == "Strong#Pass1"
    assert "do not match" in rejected(validate_new_password("Strong#Pass1", "Strong#Pass2"))
    assert "special character" in rejected(validate_new_password("Weakpass11", "Weakpass11"))
    assert "your name" in rejected(validate_new_password("Hamza#2026x", "Hamza#2026x", full_name="Hamza Khan"))


def test_full_name():
    assert ok(validate_full_name("  Abdul   Rehman ")) == "Abdul Rehman"
    rejected(validate_full_name("R2D2"))
    rejected(validate_full_name(""))


def test_course_code_is_normalised():
    assert ok(validate_course_code(" cs-201 ")) == "CS-201"
    assert ok(validate_course_code("")) is None
    rejected(validate_course_code("CS"))
    rejected(validate_course_code("CS_201"))


def test_topic_name_rejects_markup():
    assert ok(validate_topic_name("Binary  Search Trees")) == "Binary Search Trees"
    rejected(validate_topic_name("<script>"))
    rejected(validate_topic_name(""))


def test_exam_date():
    tomorrow = date.today() + timedelta(days=1)
    assert ok(validate_exam_date(tomorrow.isoformat())) == tomorrow
    assert ok(validate_exam_date("")) is None
    rejected(validate_exam_date("2026-02-30"))
    rejected(validate_exam_date("13/12/2026"))
    rejected(validate_exam_date((date.today() - timedelta(days=1)).isoformat()))
    rejected(validate_exam_date((date.today() + timedelta(days=800)).isoformat()))
    # Re-saving a course whose exam already passed keeps its date
    past = date.today() - timedelta(days=5)
    assert ok(validate_exam_date(past.isoformat(), current=past)) == past


def test_levels_and_readiness():
    assert ok(validate_importance("High")) == "High"
    assert ok(validate_importance("")) is None
    rejected(validate_importance("Very high"))
    assert ok(validate_readiness(None)) == "Not Yet Assessed"
    rejected(validate_readiness("Great"))


def test_study_hours():
    assert ok(validate_study_hours([1, 2, 0, 1.5, 3, 8, 0])) == [1.0, 2.0, 0.0, 1.5, 3.0, 8.0, 0.0]
    rejected(validate_study_hours([1] * 6))
    rejected(validate_study_hours([1, 2, 0, 1.25, 3, 8, 0]))
    rejected(validate_study_hours([1, 2, 0, 17, 3, 8, 0]))
    rejected(validate_study_hours([True, 2, 0, 1, 3, 8, 0]))


def test_ids_and_tokens():
    assert is_valid_db_id(1) and not is_valid_db_id(0) and not is_valid_db_id(2**31)
    assert is_valid_session_token("a" * 64)
    assert not is_valid_session_token("A" * 64)
    assert not is_valid_session_token("a" * 63)


QUESTION = {"question": "What does x < y mean?", "options": ["less than", "greater than"], "correctIndex": 0}


def test_quiz_question_allows_code_symbols():
    q = ok(validate_quiz_question(QUESTION, 2, 4))
    assert q == {
        "question": "What does x < y mean?",
        "options": ["less than", "greater than"],
        "correct_index": 0,
        "explanation": None,
    }


@pytest.mark.parametrize(
    "change, message",
    [
        ({"question": "Hi"}, "between"),
        ({"options": ["only one"]}, "between 2 and 4"),
        ({"options": ["a", "b", "c", "d", "e"]}, "between 2 and 4"),
        ({"options": ["Same", "same"]}, "different"),
        ({"options": ["a", ""]}, "required"),
        ({"options": "a, b"}, "list"),
        ({"correctIndex": 2}, "correct"),
        ({"correctIndex": True}, "correct"),
        ({"explanation": "x" * 301}, "between"),
    ],
)
def test_quiz_question_rejections(change, message):
    assert message in rejected(validate_quiz_question({**QUESTION, **change}, 2, 4))


def test_quiz_answers():
    assert ok(validate_quiz_answers({"5": 1, "6": None}, {5, 6})) == {5: 1, 6: None}
    rejected(validate_quiz_answers({"7": 0}, {5, 6}))
    rejected(validate_quiz_answers({"5": "1"}, {5, 6}))
    rejected(validate_quiz_answers([1, 2], {5, 6}))


@pytest.mark.parametrize(
    "email,hint",
    [
        ("ali@gmial.com", "ali@gmail.com"),
        ("sara@yahoo.co", "sara@yahoo.com"),
        ("x.y@hotmail.con", "x.y@hotmail.com"),
    ],
)
def test_signup_email_catches_provider_typos(email, hint):
    value, msg = validate_signup_email(email)
    assert value is None and hint in msg


def test_signup_email_rejects_temporary_inboxes():
    value, msg = validate_signup_email("someone@mailinator.com")
    assert value is None and "temporary" in msg


def test_signup_email_accepts_real_addresses():
    assert validate_signup_email(" Student@SZABIST.edu.pk ") == ("student@szabist.edu.pk", None)
    assert validate_signup_email("a.khan@gmail.com") == ("a.khan@gmail.com", None)
    assert validate_signup_email("bad@")[0] is None
