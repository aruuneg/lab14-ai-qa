#!/usr/bin/env python3
"""Rule-based data-quality checks for the staff dataset."""
import csv
import re
import sys
from collections import Counter
from datetime import date

AS_OF = date(2026, 9, 1)
STALE_BEFORE = date(2024, 9, 1)
REQUIRED_FIELDS = (
    "staff_id", "lastname", "firstname", "unit_id", "unit_name",
    "job_title", "education", "email", "hire_date", "updated_at",
)
PLACEHOLDERS = {"", "-", "0", "мэдээлэл байхгүй", "байхгүй"}
JOB_TITLES = {
    "Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш",
    "Мэргэжилтэн", "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч",
    "Инженер", "Менежер",
}
EDUCATION_LEVELS = {"Бакалавр", "Магистр", "Доктор"}
NAME_PATTERN = re.compile(r"[А-Яа-яЁёӨөҮү]+(?:-[А-Яа-яЁёӨөҮү]+)*")
EMAIL_PATTERN = re.compile(r"[^\s@]+@[^\s@.]+(?:\.[^\s@.]+)+")
ROOM_PATTERN = re.compile(r"[0-9]{3}[а-яёөү]?")


def load(path):
    """Load CSV records as (file_line_number, dictionary) pairs."""
    with open(path, encoding="utf-8", newline="") as file:
        return [(number, row) for number, row in enumerate(csv.DictReader(file), start=2)]


def _value(row, field):
    return (row.get(field) or "").strip()


def _has_value(value):
    return value.strip().casefold() not in PLACEHOLDERS


def _iso_date(value):
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def check_uniqueness(rows):
    found = []
    seen_rows = set()
    id_owners = {}
    for number, row in rows:
        signature = tuple(row.values())
        if signature in seen_rows:
            found.append((number, "U1 яг ижил мөр"))
        seen_rows.add(signature)

        staff_id = _value(row, "staff_id")
        if _has_value(staff_id):
            owner = (_value(row, "lastname"), _value(row, "firstname"))
            owners = id_owners.setdefault(staff_id, set())
            if owners and owner not in owners:
                found.append((number, "U2 staff_id өөр хүнд давхар"))
            owners.add(owner)
    return found


def check_completeness(rows):
    found = []
    for number, row in rows:
        for field in REQUIRED_FIELDS:
            if not _has_value(_value(row, field)):
                found.append((number, f"C1 {field} утгагүй"))
    return found


def check_validity(rows):
    found = []
    for number, row in rows:
        staff_id = _value(row, "staff_id")
        if _has_value(staff_id) and not re.fullmatch(r"S[0-9]{5}", staff_id):
            found.append((number, "V1 staff_id формат"))

        email = _value(row, "email")
        if _has_value(email) and not EMAIL_PATTERN.fullmatch(email):
            found.append((number, "V2 email формат"))

        phone = _value(row, "ext_phone")
        if _has_value(phone) and not re.fullmatch(r"[0-9]{4}", phone):
            found.append((number, "V3 ext_phone формат"))

        room = _value(row, "room")
        if _has_value(room) and not ROOM_PATTERN.fullmatch(room):
            found.append((number, "V4 room формат"))

        hire_date = _value(row, "hire_date")
        if _has_value(hire_date):
            parsed = _iso_date(hire_date)
            if parsed is None:
                found.append((number, "V5 hire_date формат"))
            elif parsed > AS_OF:
                found.append((number, "V6 hire_date ирээдүй"))

        updated_at = _value(row, "updated_at")
        if _has_value(updated_at) and _iso_date(updated_at) is None:
            found.append((number, "V7 updated_at формат"))
    return found


def check_consistency(rows):
    found = []
    for number, row in rows:
        for field in ("lastname", "firstname"):
            value = row.get(field) or ""
            if _has_value(value) and not NAME_PATTERN.fullmatch(value):
                found.append((number, f"C2 {field} бичлэг"))

        job_title = _value(row, "job_title")
        if _has_value(job_title) and job_title not in JOB_TITLES:
            found.append((number, "C3 job_title жагсаалтаас гадуур"))

        education = _value(row, "education")
        if _has_value(education) and education not in EDUCATION_LEVELS:
            found.append((number, "C4 education жагсаалтаас гадуур"))
    return found


def check_accuracy(rows, units):
    found = []
    for number, row in rows:
        unit_id = _value(row, "unit_id")
        if not _has_value(unit_id):
            continue
        if unit_id not in units:
            found.append((number, "A1 unit_id лавлахад байхгүй"))
            continue
        if _has_value(_value(row, "unit_name")) and _value(row, "unit_name") != units[unit_id]:
            found.append((number, "A2 unit_name лавлахтай таарахгүй"))
    return found


def check_timeliness(rows):
    found = []
    for number, row in rows:
        value = _value(row, "updated_at")
        if not _has_value(value):
            continue
        parsed = _iso_date(value)
        if parsed is not None and parsed < STALE_BEFORE:
            found.append((number, "T1 updated_at хуучирсан"))
    return found


def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Return file lines whose quasi-identifier combination occurs once."""
    keys = [
        tuple(_value(row, field) for field in qi)
        for _, row in rows
    ]
    counts = Counter(keys)
    return [
        number
        for (number, _), key in zip(rows, keys)
        if counts[key] == 1
    ]


DIMENSIONS = [
    ("Uniqueness", check_uniqueness),
    ("Completeness", check_completeness),
    ("Validity", check_validity),
    ("Consistency", check_consistency),
    ("Accuracy", check_accuracy),
    ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {row["unit_id"]: row["unit_name"] for _, row in load(units_path)}
    total, summary = len(rows), {}
    for dimension, checker in DIMENSIONS:
        findings = checker(rows, units) if dimension == "Accuracy" else checker(rows)
        print(f"\n== {dimension} ==")
        for number, reason in findings:
            print(f"  Мөр {number}: {reason}")
        summary[dimension] = len({number for number, _ in findings})

    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dimension, _ in DIMENSIONS:
        bad = summary[dimension]
        score = 100 * (total - bad) / total if total else 100.0
        print(f"{dimension:<14}{bad:>15}{score:>8.1f}%")
    print(
        "\nk-anonymity (unit_id, job_title, education): "
        f"ганц таарах (k=1) мөр — {len(k_anonymity(rows))}"
    )
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python check_staff.py staff.csv units.csv")
    sys.stdout.reconfigure(encoding="utf-8")
    run(sys.argv[1], sys.argv[2])
