"""Tests for each quality rule, including clean edge cases."""
import pytest

from check_staff import (
    check_accuracy,
    check_completeness,
    check_consistency,
    check_timeliness,
    check_uniqueness,
    check_validity,
    k_anonymity,
)


def row(**kw):
    """Толины бүх дүрмийг хангасан ЦЭВЭР мөр. Шаардлагатай талбараа kw-ээр дар."""
    base = {
        "staff_id": "S10001", "lastname": "Бат", "firstname": "Болд",
        "unit_id": "U01", "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш", "education": "Магистр",
        "email": "bold.b@example.edu", "ext_phone": "1234", "room": "304",
        "hire_date": "2015-09-01", "updated_at": "2026-03-01",
    }
    base.update(kw)
    return base


def rows_of(*dicts):
    return [(n, d) for n, d in enumerate(dicts, start=2)]


UNITS = {
    "U01": "Компьютерийн ухааны тэнхим",
    "U02": "Программ хангамжийн тэнхим",
}


def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []


def test_u2_reused_id_for_another_person_is_found():
    rows = rows_of(row(), row(staff_id="S10001", lastname="Сүх"))
    assert check_uniqueness(rows) == [(3, "U2 staff_id өөр хүнд давхар")]


def test_u2_same_id_and_same_person_is_not_a_collision():
    rows = rows_of(row(), row(staff_id="S10001", email="bold.new@example.edu"))
    assert check_uniqueness(rows) == []


def test_completeness_finds_required_placeholder():
    assert check_completeness(rows_of(row(email="  "))) == [
        (2, "C1 email утгагүй")
    ]


@pytest.mark.parametrize("placeholder", ["-", "0", "мэдээлэл байхгүй", "байхгүй"])
def test_completeness_finds_documented_placeholder_variants(placeholder):
    assert check_completeness(rows_of(row(email=placeholder)))[0][0] == 2


def test_completeness_allows_empty_optional_fields():
    assert check_completeness(rows_of(row(ext_phone="", room=""))) == []


def test_validity_finds_malformed_email_phone_and_future_hire_date():
    found = check_validity(
        rows_of(row(email="a@example", ext_phone="123", hire_date="2027-01-01"))
    )
    assert found == [
        (2, "V2 email формат"),
        (2, "V3 ext_phone формат"),
        (2, "V6 hire_date ирээдүй"),
    ]


def test_validity_allows_optional_empty_values_and_valid_room_suffix():
    assert check_validity(rows_of(row(ext_phone="", room="321а"))) == []


def test_validity_rejects_non_calendar_date():
    assert check_validity(rows_of(row(updated_at="2026-02-30"))) == [
        (2, "V7 updated_at формат")
    ]


def test_validity_rejects_email_with_empty_domain_label():
    assert check_validity(rows_of(row(email="user@.example"))) == [
        (2, "V2 email формат")
    ]


def test_consistency_finds_latin_name_and_unknown_controlled_value():
    found = check_consistency(
        rows_of(row(lastname="Smith", education="Магист"))
    )
    assert found == [
        (2, "C2 lastname бичлэг"),
        (2, "C4 education жагсаалтаас гадуур"),
    ]


def test_consistency_finds_extra_name_spaces():
    assert check_consistency(rows_of(row(firstname="Болд ")))[0][0] == 2


def test_consistency_allows_cyrillic_hyphenated_name_and_controls():
    assert check_consistency(
        rows_of(row(lastname="Бат-Эрдэнэ", job_title="Багш", education="Магистр"))
    ) == []


def test_accuracy_finds_unknown_unit_and_mismatched_unit_name():
    found = check_accuracy(
        rows_of(
            row(unit_id="U99", unit_name="Буруу"),
            row(unit_id="U02", unit_name="Буруу"),
        ),
        UNITS,
    )
    assert found == [
        (2, "A1 unit_id лавлахад байхгүй"),
        (3, "A2 unit_name лавлахтай таарахгүй"),
    ]


def test_accuracy_accepts_reference_match():
    assert check_accuracy(
        rows_of(row(unit_id="U02", unit_name=UNITS["U02"])), UNITS
    ) == []


def test_timeliness_flags_only_dates_before_cutoff():
    found = check_timeliness(
        rows_of(
            row(updated_at="2024-08-31"),
            row(staff_id="S10002", updated_at="2024-09-01"),
        )
    )
    assert found == [(2, "T1 updated_at хуучирсан")]


def test_timeliness_does_not_duplicate_invalid_date_finding():
    assert check_timeliness(rows_of(row(updated_at="not-a-date"))) == []


def test_k_anonymity_returns_only_singleton_combinations():
    rows = rows_of(
        row(),
        row(staff_id="S10002", firstname="Сүх"),
        row(staff_id="S10003", unit_id="U02"),
    )
    assert k_anonymity(rows) == [4]


def test_k_anonymity_has_no_singletons_for_repeated_combinations():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх"))
    assert k_anonymity(rows) == []
