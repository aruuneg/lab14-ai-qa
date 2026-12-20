import csv

import pytest

from check_data import EXPECTED_FIELDS, EXPECTED_RECORDS, validate


def write_users(path, rows, fields=EXPECTED_FIELDS):
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def valid_user(number, **changes):
    user = {
        "name": f"Alex Sample {number:02}",
        "email": f"user{number:03}@example.test",
        "age": str(20 + number),
        "country": "Exampleland",
        "role": "QA Analyst",
    }
    user.update(changes)
    return user


def twenty_users():
    return [valid_user(number) for number in range(1, EXPECTED_RECORDS + 1)]


def test_clean_twenty_user_rows_have_no_findings(tmp_path):
    path = tmp_path / "users.csv"
    write_users(path, twenty_users())
    assert validate(path) == []


def test_wrong_record_count_is_reported_at_header_line(tmp_path):
    path = tmp_path / "users.csv"
    write_users(path, twenty_users()[:-1])
    assert validate(path) == [
        (1, "ROW_COUNT", "expected 20 data rows, found 19")
    ]


def test_missing_email_and_country_are_reported_with_csv_line_numbers(tmp_path):
    path = tmp_path / "users.csv"
    rows = twenty_users()
    rows[0].update(email=" ", country="")
    write_users(path, rows)
    assert validate(path) == [
        (2, "MISSING", "email is empty"),
        (2, "MISSING", "country is empty"),
    ]


def test_email_format_and_case_insensitive_duplicate_are_reported(tmp_path):
    path = tmp_path / "users.csv"
    rows = twenty_users()
    rows[1]["email"] = "not-an-email"
    rows[2]["email"] = rows[0]["email"].upper()
    write_users(path, rows)
    assert validate(path) == [
        (3, "EMAIL_FORMAT", "email must be one address"),
        (4, "EMAIL_DUPLICATE", "duplicate email USER001@EXAMPLE.TEST"),
    ]


@pytest.mark.parametrize("age", ["0", "120", "-1"])
def test_age_outside_open_interval_is_reported(tmp_path, age):
    path = tmp_path / "users.csv"
    rows = twenty_users()
    rows[0]["age"] = age
    write_users(path, rows)
    assert validate(path) == [
        (2, "AGE_RANGE", "age must be greater than 0 and less than 120")
    ]


@pytest.mark.parametrize("age", ["1", "119"])
def test_age_interval_boundaries_are_accepted(tmp_path, age):
    path = tmp_path / "users.csv"
    rows = twenty_users()
    rows[0]["age"] = age
    write_users(path, rows)
    assert validate(path) == []


def test_non_integer_age_is_reported(tmp_path):
    path = tmp_path / "users.csv"
    rows = twenty_users()
    rows[0]["age"] = "twenty"
    write_users(path, rows)
    assert validate(path) == [(2, "AGE_FORMAT", "age must be an integer")]


def test_bad_fixture_seeds_each_required_failure_type():
    findings = validate("users-bad.csv")
    assert {code for _, code, _ in findings} == {
        "ROW_COUNT",
        "EMAIL_DUPLICATE",
        "EMAIL_FORMAT",
        "MISSING",
        "AGE_RANGE",
    }


def test_unexpected_columns_are_reported(tmp_path):
    path = tmp_path / "users.csv"
    fields = ("name", "email", "age")
    rows = [
        {"name": user["name"], "email": user["email"], "age": user["age"]}
        for user in twenty_users()
    ]
    write_users(path, rows, fields=fields)
    assert validate(path) == [
        (1, "SCHEMA", "columns must be name,email,age,country,role")
    ]
