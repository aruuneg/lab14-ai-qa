import csv

from check_data import validate


FIELDS = ["user_id", "name", "email", "age", "phone"]


def write_users(path, rows):
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def valid_user(**changes):
    user = {
        "user_id": "U001",
        "name": "Fictional User 001",
        "email": "user001@example.test",
        "age": "25",
        "phone": "2025550100",
    }
    user.update(changes)
    return user


def test_clean_user_rows_have_no_findings(tmp_path):
    path = tmp_path / "users.csv"
    write_users(path, [valid_user(), valid_user(user_id="U002", email="u2@example.test")])
    assert validate(path) == []


def test_seeded_row_issues_are_reported(tmp_path):
    path = tmp_path / "users.csv"
    write_users(
        path,
        [
            valid_user(),
            valid_user(
                user_id="U001",
                email="not-an-email",
                age="-5",
                phone="123",
            ),
        ],
    )
    assert [code for _, code, _ in validate(path)] == [
        "ID_DUPLICATE",
        "EMAIL_FORMAT",
        "AGE_RANGE",
        "PHONE_FORMAT",
    ]
