"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
from check_staff import (
    check_uniqueness, check_completeness, check_validity, check_consistency,
    check_accuracy, check_timeliness, k_anonymity,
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


def why(found, code):
    """Олдсон зөрчлүүдээс тухайн кодтой мөрийн дугааруудыг буцаана."""
    return [n for n, w in found if w.startswith(code)]


UNITS = {"U01": "Компьютерийн ухааны тэнхим", "U02": "Программ хангамжийн тэнхим"}


# ---------------------------------------------------------------- Uniqueness
def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []


def test_u2_same_id_different_person_is_found_on_lower_row():
    rows = rows_of(row(), row(lastname="Дорж", firstname="Сайхан"))
    assert why(check_uniqueness(rows), "U2") == [3]


def test_u2_same_id_same_person_is_not_u2():
    # яг ижил мөр нь U1, U2 биш (нэг хүн давхар бүртгэгдсэн)
    rows = rows_of(row(), row())
    assert why(check_uniqueness(rows), "U2") == []


# ---------------------------------------------------------------- Completeness
def test_c1_placeholder_in_required_field_is_found():
    rows = rows_of(row(email="-"), row(staff_id="S2", email="  "), row(staff_id="S3", education=""))
    assert why(check_completeness(rows), "C1") == [2, 3, 4]


def test_c1_latin_v_placeholder_is_found():
    # "байхгvй" нь латин v-тэй хуурамч үг
    rows = rows_of(row(email="мэдээлэл байхгvй"))
    assert why(check_completeness(rows), "C1") == [2]


def test_c2_zero_in_optional_field_is_found():
    rows = rows_of(row(ext_phone="0"), row(staff_id="S2", room="мэдээлэл байхгүй"))
    assert why(check_completeness(rows), "C2") == [2, 3]


def test_c_clean_row_and_empty_optional_are_not_flagged():
    # заавал биш талбар хоосон бол зөрчил биш
    rows = rows_of(row(), row(staff_id="S2", ext_phone="", room=""))
    assert check_completeness(rows) == []


# ---------------------------------------------------------------- Validity
def test_v2_two_emails_in_one_cell_is_found():
    rows = rows_of(row(email="a@example.edu, b@example.edu"), row(staff_id="S2", email="bad.example.edu"))
    assert why(check_validity(rows), "V2") == [2, 3]


def test_v_placeholder_is_not_validity_violation():
    # утга байхгүй бол формат шалгахгүй (давхар тооцохгүй)
    rows = rows_of(row(email="-", ext_phone="0", room="мэдээлэл байхгүй"))
    assert check_validity(rows) == []


def test_v_formats_phone_room_staff_id():
    rows = rows_of(row(ext_phone="123"), row(staff_id="S10002", room="3045"), row(staff_id="X10003"))
    found = check_validity(rows)
    assert why(found, "V3") == [2] and why(found, "V4") == [3] and why(found, "V1") == [4]


def test_v6_hire_date_boundary_as_of_is_valid_next_day_is_not():
    rows = rows_of(row(hire_date="2026-09-01"), row(staff_id="S2", hire_date="2026-09-02"))
    assert why(check_validity(rows), "V6") == [3]


def test_v5_impossible_date_is_found_and_clean_row_is_not():
    rows = rows_of(row(hire_date="2020-13-45"), row(staff_id="S2"))
    assert why(check_validity(rows), "V5") == [2]


def test_v_clean_room_with_cyrillic_letter_is_valid():
    assert check_validity(rows_of(row(room="321а"))) == []


# ---------------------------------------------------------------- Consistency
def test_cs1_extra_space_in_name_is_found():
    rows = rows_of(row(lastname="Бат "), row(staff_id="S2", firstname="Бат Эрдэнэ"))
    assert why(check_consistency(rows), "CS1") == [2, 3]


def test_cs2_latin_letter_in_name_is_found():
    # латин "B", "a" нь кирилл "В", "а"-тай нүдэнд ижил харагддаг
    rows = rows_of(row(firstname="Bолд"), row(staff_id="S2", lastname="Бaт"))
    assert why(check_consistency(rows), "CS2") == [2, 3]


def test_cs4_education_variants_are_found():
    rows = rows_of(row(education="магистр"), row(staff_id="S2", education="Master"),
                   row(staff_id="S3", education="Доктор (Ph.D)"), row(staff_id="S4", education="Магистр "))
    assert why(check_consistency(rows), "CS4") == [2, 3, 4, 5]


def test_cs_clean_hyphenated_name_and_valid_values_are_not_flagged():
    assert check_consistency(rows_of(row(lastname="Бат-Эрдэнэ"))) == []


def test_cs3_job_title_outside_list_is_found():
    assert why(check_consistency(rows_of(row(job_title="Ректор"))), "CS3") == [2]


# ---------------------------------------------------------------- Accuracy
def test_a1_unknown_unit_id_is_found():
    assert why(check_accuracy(rows_of(row(unit_id="U99")), UNITS), "A1") == [2]


def test_a2_unit_name_mismatch_is_found():
    assert why(check_accuracy(rows_of(row(unit_name="Физикийн тэнхим")), UNITS), "A2") == [2]


def test_a_matching_unit_is_not_flagged():
    assert check_accuracy(rows_of(row()), UNITS) == []


# ---------------------------------------------------------------- Timeliness
def test_t1_old_record_is_found():
    assert why(check_timeliness(rows_of(row(updated_at="2023-01-15"))), "T1") == [2]


def test_t1_boundary_2024_09_01_is_not_stale_but_day_before_is():
    rows = rows_of(row(updated_at="2024-09-01"), row(staff_id="S2", updated_at="2024-08-31"))
    assert why(check_timeliness(rows), "T1") == [3]


def test_t_recent_record_is_not_flagged():
    assert check_timeliness(rows_of(row())) == []


# ---------------------------------------------------------------- k-anonymity
def test_k1_unique_combination_is_found():
    rows = rows_of(row(), row(staff_id="S2", education="Доктор"), row(staff_id="S3", education="Доктор"))
    assert k_anonymity(rows) == [2]


def test_k_group_of_two_is_not_k1():
    rows = rows_of(row(), row(staff_id="S2"))
    assert k_anonymity(rows) == []
