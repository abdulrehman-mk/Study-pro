"""
StudyWise curated catalog: degree programs, their main courses, and the
key topics of each course, used for suggestions when adding courses and
topics. The data itself lives in catalog_data.py as plain text.
"""

import re

from catalog_data import COURSES, PROGRAMS

OTHER_PROGRAM = "Other / Enter Manually"


def _parse_programs(text):
    groups, courses_by_program = [], {}
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("## "):
            groups.append({"group": line[3:].strip(), "programs": []})
            continue
        name, _, rest = line.partition(":")
        name = name.strip()
        courses = []
        for item in rest.split(";"):
            code, _, course = item.strip().partition(" ")
            courses.append({"name": course.strip(), "code": code.strip()})
        groups[-1]["programs"].append(name)
        courses_by_program[name] = courses
    return groups, courses_by_program


def _parse_courses(text):
    topics = {}
    for line in text.strip().splitlines():
        if not line.strip():
            continue
        name, _, rest = line.partition("|")
        topics[name.strip()] = [t.strip() for t in rest.split(";") if t.strip()]
    return topics


PROGRAM_GROUPS, PROGRAM_COURSES = _parse_programs(PROGRAMS)
COURSE_TOPICS = _parse_courses(COURSES)
COMMON_PROGRAMS = [p for g in PROGRAM_GROUPS for p in g["programs"]] + [OTHER_PROGRAM]


def _norm(text):
    """Lowercase words only: 'Data Structures & Algorithms' -> 'data structures and algorithms'."""
    text = text.lower().replace("&", " and ")
    return " ".join(re.findall(r"[a-z0-9]+", text))


_TOPICS_BY_NORM = {_norm(name): topics for name, topics in COURSE_TOPICS.items()}

# Short names students often type, mapped to a catalog course
ALIASES = {
    "pf": "Programming Fundamentals",
    "programming": "Programming Fundamentals",
    "intro to programming": "Programming Fundamentals",
    "introduction to programming": "Programming Fundamentals",
    "computer programming": "Programming Fundamentals",
    "oop": "Object-Oriented Programming",
    "oops": "Object-Oriented Programming",
    "dsa": "Data Structures & Algorithms",
    "ds": "Data Structures & Algorithms",
    "data structures": "Data Structures & Algorithms",
    "daa": "Design & Analysis of Algorithms",
    "algorithms": "Design & Analysis of Algorithms",
    "dld": "Digital Logic Design",
    "coal": "Computer Organization & Assembly Language",
    "assembly language": "Computer Organization & Assembly Language",
    "dbms": "Database Systems",
    "db": "Database Systems",
    "database": "Database Systems",
    "databases": "Database Systems",
    "os": "Operating Systems",
    "cn": "Computer Networks",
    "networking": "Computer Networks",
    "data communication and networks": "Computer Networks",
    "toa": "Theory of Automata",
    "automata": "Theory of Automata",
    "tafl": "Theory of Automata",
    "theory of computation": "Theory of Automata",
    "se": "Software Engineering",
    "sre": "Software Requirements Engineering",
    "sda": "Software Design & Architecture",
    "sqa": "Software Quality Engineering",
    "software testing": "Software Quality Engineering",
    "spm": "Software Project Management",
    "hci": "Human-Computer Interaction",
    "ai": "Artificial Intelligence",
    "ml": "Machine Learning",
    "dl": "Deep Learning",
    "nlp": "Natural Language Processing",
    "cv": "Computer Vision",
    "rl": "Reinforcement Learning",
    "pdc": "Parallel & Distributed Computing",
    "is": "Information Security",
    "web development": "Web Engineering",
    "web programming": "Web Engineering",
    "mad": "Mobile Application Development",
    "android development": "Mobile Application Development",
    "dsp": "Digital Signal Processing",
    "ede": "Electronic Devices & Circuits",
    "electronics": "Electronic Devices & Circuits",
    "linear circuit analysis": "Circuit Analysis",
    "electric circuits": "Circuit Analysis",
    "emft": "Electromagnetic Field Theory",
    "de": "Differential Equations",
    "ode": "Differential Equations",
    "pde": "Partial Differential Equations",
    "la": "Linear Algebra",
    "statistics": "Probability & Statistics",
    "stats": "Probability & Statistics",
    "calculus": "Calculus I",
    "calculus and analytical geometry": "Calculus I",
    "multivariable calculus": "Calculus II",
    "accounting": "Financial Accounting",
    "principles of accounting": "Financial Accounting",
    "cost accounting": "Cost & Management Accounting",
    "management accounting": "Cost & Management Accounting",
    "finance": "Financial Management",
    "marketing": "Principles of Marketing",
    "marketing management": "Principles of Marketing",
    "management": "Principles of Management",
    "hrm": "Human Resource Management",
    "ob": "Organizational Behavior",
    "economics": "Microeconomics",
    "principles of economics": "Microeconomics",
    "micro": "Microeconomics",
    "macro": "Macroeconomics",
    "psychology": "Introduction to Psychology",
    "general psychology": "Introduction to Psychology",
    "anatomy": "Gross Anatomy",
    "english": "Business Communication",
    "communication skills": "Business Communication",
    "technical writing": "Business Communication",
    "ir": "Introduction to International Relations",
    "political science": "Introduction to Political Science",
    "constitutional law": "Constitutional Law of Pakistan",
    "contract law": "Law of Contract",
    "torts": "Law of Torts",
    "cpc": "Civil Procedure Code",
    "crpc": "Criminal Procedure Code",
}
_ALIASES = {_norm(k): v for k, v in ALIASES.items()}


def get_suggested_courses_for_program(program_name):
    """Main courses of a degree program, or [] when the program is not listed."""
    if not program_name:
        return []
    wanted = _norm(program_name)
    for name, courses in PROGRAM_COURSES.items():
        if _norm(name) == wanted:
            return courses
    # Slight variations such as "Computer Science" or "BSCS Computer Science"
    for name, courses in PROGRAM_COURSES.items():
        key = _norm(name)
        if key in wanted or wanted in key:
            return courses
    for name, courses in PROGRAM_COURSES.items():
        key = re.sub(r"^(bs|be|bachelor of) ", "", _norm(name))
        if len(key) > 3 and (key in wanted or wanted in key):
            return courses
    return []


def get_suggested_topics_for_course(course_name):
    """
    Key topics of a course. Matches the exact catalog name first, then a
    common short name (DSA, OOP, DBMS...), then the longest catalog course
    name found inside what the student typed (or the other way round).
    """
    if not course_name:
        return []
    typed = _norm(course_name)
    if not typed:
        return []
    if typed in _TOPICS_BY_NORM:
        return _TOPICS_BY_NORM[typed]
    if typed in _ALIASES:
        return COURSE_TOPICS[_ALIASES[typed]]

    contained = [key for key in _TOPICS_BY_NORM if f" {key} " in f" {typed} "]
    if contained:
        return _TOPICS_BY_NORM[max(contained, key=len)]
    containing = [key for key in _TOPICS_BY_NORM if len(typed) >= 4 and f" {typed} " in f" {key} "]
    if containing:
        return _TOPICS_BY_NORM[min(containing, key=len)]
    # A typed name that contains a short name, such as "OOP in Java"
    words = f" {typed} "
    for alias, target in sorted(_ALIASES.items(), key=lambda a: -len(a[0])):
        if len(alias) >= 3 and f" {alias} " in words:
            return COURSE_TOPICS[target]
    return []
