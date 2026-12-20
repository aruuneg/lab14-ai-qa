import pytest

from validators import is_valid_email, password_strength


@pytest.mark.parametrize(
    ("email", "expected"),
    [
        ("user@example.com", True),
        ("user@sub.example.com", True),
        ("@example.com", False),
        ("userexample.com", False),
        ("user@@example.com", False),
        ("user@example", False),
        ("a@.com", False),
        ("user@test.com", False),
        ("user@TEST.COM", False),
        ("user@test.com.evil", True),
        ("user@sub.test.com", True),
    ],
)
def test_email_specification(email, expected):
    assert is_valid_email(email) is expected


@pytest.mark.parametrize(
    ("password", "expected"),
    [
        ("", "weak"),
        ("abc1234", "weak"),
        ("abc12345", "strong"),
        ("abcdefgh", "medium"),
        ("12345678", "medium"),
    ],
)
def test_password_strength_specification(password, expected):
    assert password_strength(password) == expected
