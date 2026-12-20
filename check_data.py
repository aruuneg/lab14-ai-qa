#!/usr/bin/env python3
"""Validate the small fictional user CSV used in Lab 14 Task 4."""
import csv
import re
import sys

EMAIL_PATTERN = re.compile(r"[^\s@]+@[^\s@.]+(?:\.[^\s@.]+)+")
USER_ID_PATTERN = re.compile(r"U[0-9]{3}")
PHONE_PATTERN = re.compile(r"[0-9]{10}")
REQUIRED_FIELDS = ("user_id", "name", "email", "age", "phone")


def validate(path):
    findings = []
    seen_ids = set()
    seen_emails = set()
    with open(path, encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != list(REQUIRED_FIELDS):
            return [(1, "SCHEMA", "unexpected CSV columns")]

        for row in reader:
            line = reader.line_num
            values = {key: (row.get(key) or "").strip() for key in REQUIRED_FIELDS}

            for field, value in values.items():
                if not value:
                    findings.append((line, "MISSING", f"{field} is empty"))

            user_id = values["user_id"]
            if user_id:
                if not USER_ID_PATTERN.fullmatch(user_id):
                    findings.append((line, "ID_FORMAT", "user_id must be U plus 3 digits"))
                if user_id in seen_ids:
                    findings.append((line, "ID_DUPLICATE", f"duplicate user_id {user_id}"))
                seen_ids.add(user_id)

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
                    if not 18 <= age_number <= 80:
                        findings.append((line, "AGE_RANGE", "age must be from 18 through 80"))

            phone = values["phone"]
            if phone and not PHONE_PATTERN.fullmatch(phone):
                findings.append((line, "PHONE_FORMAT", "phone must contain 10 digits"))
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
