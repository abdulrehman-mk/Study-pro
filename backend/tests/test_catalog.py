"""Program, course and topic suggestions."""

import re
from pathlib import Path

from catalog import (
    ALIASES,
    COMMON_PROGRAMS,
    COURSE_TOPICS,
    PROGRAM_COURSES,
    PROGRAM_GROUPS,
    get_suggested_courses_for_program,
    get_suggested_topics_for_course,
)


def test_every_program_course_has_topics():
    missing = {c["name"] for courses in PROGRAM_COURSES.values() for c in courses} - set(COURSE_TOPICS)
    assert not missing


def test_every_alias_points_at_a_course():
    assert set(ALIASES.values()) <= set(COURSE_TOPICS)


def test_programs_have_enough_courses_and_topics():
    assert len(PROGRAM_COURSES) >= 25
    for program, courses in PROGRAM_COURSES.items():
        assert len(courses) >= 10, program
        assert all(c["code"] and c["name"] for c in courses)
        assert len({c["name"] for c in courses}) == len(courses), program
    for course, topics in COURSE_TOPICS.items():
        assert 6 <= len(topics) <= 10, course
        assert len(set(topics)) == len(topics), course


def test_frontend_program_list_matches():
    source = (Path(__file__).resolve().parents[2] / "frontend/src/lib/programs.js").read_text()
    listed = re.findall(r"^\s+'([^']+)',", source, re.M)
    assert listed == [p for g in PROGRAM_GROUPS for p in g["programs"]]
    assert COMMON_PROGRAMS[-1].startswith("Other")


def test_course_suggestions_for_a_program():
    names = [c["name"] for c in get_suggested_courses_for_program("BS Computer Science")]
    assert "Operating Systems" in names and "Theory of Automata" in names
    assert get_suggested_courses_for_program("bs computer science") == get_suggested_courses_for_program(
        "BS Computer Science"
    )
    assert get_suggested_courses_for_program("Computer Science")
    assert get_suggested_courses_for_program("BS Underwater Basket Weaving") == []
    assert get_suggested_courses_for_program("") == []


def test_topic_suggestions_match_typed_names():
    assert get_suggested_topics_for_course("Operating Systems") == COURSE_TOPICS["Operating Systems"]
    assert get_suggested_topics_for_course("DSA") == COURSE_TOPICS["Data Structures & Algorithms"]
    assert get_suggested_topics_for_course("dbms") == COURSE_TOPICS["Database Systems"]
    assert (
        get_suggested_topics_for_course("Data Structures and Algorithms")
        == COURSE_TOPICS["Data Structures & Algorithms"]
    )
    assert get_suggested_topics_for_course("Advanced Operating Systems") == COURSE_TOPICS["Operating Systems"]
    assert get_suggested_topics_for_course("OOP in Java") == COURSE_TOPICS["Object-Oriented Programming"]
    assert get_suggested_topics_for_course("Calculus") == COURSE_TOPICS["Calculus I"]
    assert get_suggested_topics_for_course("Basket Weaving") == []
    assert get_suggested_topics_for_course("") == []
