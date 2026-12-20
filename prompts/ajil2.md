# Task 2 prompt and generated test specification

- Assistant: GitHub Copilot (Auto; the runtime did not expose a concrete model name)
- Captured: 2026-12-20
- Status: generated during this session's audit; not a reconstruction of a historical interaction.

## Prompt

Read the complete `validators.py` file, including its docstring. Treat the
docstring as the specification if it conflicts with the code. Write
specification-based pytest cases for `is_valid_email` and `password_strength`.
Cover positive and negative email cases, the blocked `test.com` domain, and
the weak/medium/strong password boundaries. Do not change the implementation.
For ambiguous cases, state the interpretation rather than hiding the case.

## Captured test output

```python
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
```

## Review decisions

The original specification-first run had 15 cases: 11 passed and four failed.
Those four were code defects: an empty local part, multiple `@` characters,
no dot in the domain, and case-insensitive `test.com` matching. The captured
16-case suite adds `a@.com`, interpreted as invalid because a domain label
cannot be empty; its pre-fix failure and post-fix pass are preserved in
`results/pytest-ai-boundary-before.txt` and
`results/pytest-ai-boundary-after.txt`. Uppercase `TEST.COM` is treated as the
blocked exact domain, while `test.com.evil` and `sub.test.com` are not exact
matches. No blind code-only run was performed: the assistant had already seen
the specification, so `results/pytest-ai-code-only.txt` is intentionally not
claimed or fabricated.
