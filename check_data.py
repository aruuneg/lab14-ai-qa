#!/usr/bin/env python3
"""Validate the synthetic users CSV used in Lab 14 Task 4."""
import csv
import re
import sys

EXPECTED_FIELDS = ("name", "email", "age", "country", "role")
EXPECTED_RECORDS = 20
EMAIL_PATTERN = re.compile(r"[^\s@]+@[^\s@.]+(?:\.[^\s@.]+)+")


def validate(path):
    findings = []
    with open(path, encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != list(EXPECTED_FIELDS):
            return [(1, "SCHEMA", f"columns must be {','.join(EXPECTED_FIELDS)}")]

        rows = [(reader.line_num, row) for row in reader]
        if len(rows) != EXPECTED_RECORDS:
            findings.append(
                (1, "ROW_COUNT", f"expected {EXPECTED_RECORDS} data rows, found {len(rows)}")
            )

        seen_emails = set()
        for line, row in rows:
            values = {field: (row.get(field) or "").strip() for field in EXPECTED_FIELDS}

            for field, value in values.items():
                if not value:
                    findings.append((line, "MISSING", f"{field} is empty"))

            email = values["email"]
            if email:
                if not EMAIL_PATTERN.fullmatch(email):
                    findings.append((line, "EMAIL_FORMAT", "email must be one address"))
                normalized_email = email.casefold()
                if normalized_email in seen_emails:
                    findings.append((line, "EMAIL_DUPLICATE", f"duplicate email {email}"))
                seen_emails.add(normalized_email)

            age = values["age"]
            if age:
                try:
                    age_number = int(age)
                except ValueError:
                    findings.append((line, "AGE_FORMAT", "age must be an integer"))
                else:
                    if not 0 < age_number < 120:
                        findings.append((line, "AGE_RANGE", "age must be greater than 0 and less than 120"))
    return findings


def main(path):
    findings = validate(path)
    if not findings:
        print(f"PASS: {path} has no detected issues.")
        return 0

    print(f"FAIL: {path} has {len(findings)} detected issue(s).")
    for line, code, message in findings:
        print(f"line {line}: {code}: {message}")
    return 1


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python check_data.py <users.csv>")
    sys.exit(main(sys.argv[1]))
