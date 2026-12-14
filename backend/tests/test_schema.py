from db.schema import TABLES, expected_columns


def test_expected_columns_reads_every_column():
    assert expected_columns(TABLES["study_sessions"]) == {
        "id",
        "student_id",
        "topic_id",
        "session_date",
        "hours",
        "status",
        "created_at",
        "updated_at",
    }
    assert expected_columns(TABLES["study_hours"]) == {"student_id", "weekday", "hours"}
    assert "plan_generated_at" in expected_columns(TABLES["students"])
    assert "unique" not in expected_columns(TABLES["email_codes"])
