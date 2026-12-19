"""
validators.py-ийн тестүүд. Тестүүдийг СПЕЦИФИКАЦИЙН дагуу бичсэн.

Нэршлийн дүрэм:
  test_email_R<n>_...     -> is_valid_email-ийн <n>-р шаардлага
  test_password_<түвшин>_ -> password_strength-ийн 'weak' / 'medium' / 'strong'
  *_boundary_*            -> зааг утга
  *_error_*               -> алдааны зам (False буцаах ёстой / буруу оролт)

Тест унавал энэ нь кодын спецификациас зөрсөн ОЛДВОР юм
(тестийн хүлээлтийг кодод тааруулаагүй).

Ажиллуулах (төслийн root-оос):  python -m pytest tests_ai -v
"""
import pytest

from validators import is_valid_email, password_strength


# ======================================================================
# is_valid_email
# ======================================================================

# ---- Happy path: бүх шаардлага биелсэн ----------------------------------
@pytest.mark.parametrize("email", [
    "a@b.co",
    "user@example.com",
    "first.last@mail.example.org",
    "x@y.z",
])
def test_email_all_rules_met_returns_true(email):
    assert is_valid_email(email) is True


# ---- R1: '@' яг НЭГ байх ёстой -----------------------------------------
def test_email_R1_no_at_sign_returns_false():
    assert is_valid_email("userexample.com") is False


def test_email_R1_boundary_exactly_one_at_returns_true():
    assert is_valid_email("u@example.com") is True


def test_email_R1_boundary_two_at_signs_returns_false():
    # Одоогийн код '@' байгаа эсэхийг л шалгадаг тул унах төлөвтэй
    assert is_valid_email("a@@b.co") is False


def test_email_R1_error_two_at_signs_separated_returns_false():
    assert is_valid_email("a@b@c.co") is False


def test_email_R1_error_many_at_signs_returns_false():
    assert is_valid_email("a@b@c@d.co") is False


def test_email_R1_error_only_at_sign_returns_false():
    assert is_valid_email("@") is False


def test_email_R1_error_empty_string_returns_false():
    assert is_valid_email("") is False


# ---- R2: '@'-ийн ДАРАА дор хаяж нэг '.' байх ёстой -----------------------
def test_email_R2_boundary_one_dot_in_domain_returns_true():
    assert is_valid_email("a@b.co") is True


def test_email_R2_boundary_multiple_dots_in_domain_returns_true():
    assert is_valid_email("a@mail.example.co.uk") is True


def test_email_R2_error_no_dot_in_domain_returns_false():
    # Код '.' шалгадаггүй тул унах төлөвтэй
    assert is_valid_email("a@b") is False


def test_email_R2_error_dot_only_before_at_returns_false():
    # '.' нь '@'-ийн ӨМНӨ талд байгаа нь тооцогдохгүй. Унах төлөвтэй
    assert is_valid_email("a.b@c") is False


def test_email_R2_error_trailing_at_no_domain_returns_false():
    assert is_valid_email("user@") is False


# ---- R3: '@'-ийн ӨМНӨХ хэсэг хоосон биш байх ёстой -----------------------
def test_email_R3_boundary_single_char_local_part_returns_true():
    assert is_valid_email("a@b.co") is True


def test_email_R3_error_empty_local_part_returns_false():
    # Код локал хэсгийг шалгадаггүй тул унах төлөвтэй
    assert is_valid_email("@b.co") is False


def test_email_R3_error_empty_local_part_with_subdomain_returns_false():
    assert is_valid_email("@mail.example.com") is False


# ---- R4: test.com домэйныг хүлээж авахгүй ------------------------------
def test_email_R4_error_test_com_domain_returns_false():
    assert is_valid_email("user@test.com") is False


def test_email_R4_error_test_com_with_dotted_local_returns_false():
    assert is_valid_email("first.last@test.com") is False


def test_email_R4_boundary_similar_domain_not_blocked_returns_true():
    # 'test.org' нь test.com биш тул зөвшөөрөгдөх ёстой
    assert is_valid_email("user@test.org") is True


def test_email_R4_boundary_longer_domain_ending_like_test_com_returns_true():
    # 'mytest.com' нь test.com домэйн БИШ (өөр домэйн) тул зөвшөөрөгдөх ёстой.
    # Код '@test.com'-оор төгсгөлийг нь шалгадаг тул энд зөв ажиллана.
    assert is_valid_email("user@mytest.com") is True


# ======================================================================
# password_strength
# ======================================================================

# ---- 'weak': урт < 8 ----------------------------------------------------
def test_password_weak_empty_string():
    assert password_strength("") == "weak"


def test_password_weak_boundary_length_7_letters_and_digits():
    # Тоо, үсэг хоёул байгаа ч урт 7 < 8 тул 'weak' байх ёстой
    assert password_strength("abc1234") == "weak"


def test_password_weak_boundary_length_7_only_letters():
    assert password_strength("abcdefg") == "weak"


def test_password_weak_boundary_length_7_only_digits():
    assert password_strength("1234567") == "weak"


def test_password_weak_single_char():
    assert password_strength("a") == "weak"


# ---- 'medium': урт >= 8, тоо ЭСВЭЛ үсэг дутуу ----------------------------
def test_password_medium_boundary_length_8_only_letters():
    assert password_strength("abcdefgh") == "medium"


def test_password_medium_boundary_length_8_only_digits():
    assert password_strength("12345678") == "medium"


def test_password_medium_long_only_letters():
    assert password_strength("abcdefghijklmnopqrstuvwxyz") == "medium"


def test_password_medium_long_only_digits():
    assert password_strength("1234567890123456") == "medium"


def test_password_medium_only_uppercase_letters_no_digit():
    assert password_strength("ABCDEFGH") == "medium"


def test_password_medium_error_symbols_only_no_digit_no_letter():
    # Тоо ч, үсэг ч байхгүй => "аль нэг нь дутуу" => medium
    assert password_strength("!@#$%^&*") == "medium"


def test_password_medium_letters_and_symbols_without_digit():
    assert password_strength("abc!@#$%") == "medium"


def test_password_medium_digits_and_symbols_without_letter():
    assert password_strength("123!@#$%") == "medium"


# ---- 'strong': урт >= 8, тоо БА үсэг хоёул байх -------------------------
def test_password_strong_boundary_length_8_letters_and_digits():
    assert password_strength("abcdefg1") == "strong"


def test_password_strong_boundary_length_8_digit_first_then_letters():
    assert password_strength("1abcdefg") == "strong"


def test_password_strong_mixed_case_and_digits_long():
    assert password_strength("Passw0rdLongEnough42") == "strong"


def test_password_strong_with_symbols_letters_and_digit():
    assert password_strength("a1!!!!!!") == "strong"


# ======================================================================
# ТОДОРХОЙГҮЙ ХЭСГҮҮД: спецификаци хариулаагүй тул тест БИЧЭЭГҮЙ.
# Бизнесийн эзнээс тодруулах шаардлагатай.
# ======================================================================
#
# [Email]
#  - "a@.com"  : '@'-ийн дараа '.' байгаа (R2 биелнэ) ч домэйны эхний хэсэг
#                хоосон. R2 нь "дор хаяж нэг '.'" гэдгээс өөр зүйл хэлээгүй.
#                Хүчинтэй юу, үгүй юу? -> ТОДОРХОЙГҮЙ.
#  - "a@b."    : төгсгөлд '.' (TLD хоосон). Мөн адил тодорхойгүй.
#  - "A@TEST.COM" : R4 нь том/жижиг үсгийг ялгах эсэхийг заагаагүй.
#                Домэйн нь жишээлбэл case-insensitive байдаг ч спец
#                тодорхой хэлээгүй. -> ТОДОРХОЙГҮЙ.
#  - "a@sub.test.com" : test.com-ийн дэд домэйныг хориглох эсэх тодорхойгүй.
#  - "a@b..co" : дараалсан цэг. Тодорхойгүй.
#  - Хоосон зай, unicode, урт хязгаар (жишээ нь " a@b.co", "а@б.мн"):
#                спецификацид байхгүй.
#  - None / str биш төрлийн оролт: спец "string" гэж заагаагүй
#                (одоогийн код TypeError шиднэ). Хүлээгдэх үйлдэл тодорхойгүй.
#
# [Password]
#  - Кирилл/unicode үсэг (жишээ "нууцүг123"): "үсэг" гэдэг нь зөвхөн латин
#                A-Z үү, эсвэл unicode үсэг бүү? Код str.isalpha() ашигладаг
#                тул кирилл үсгийг үсэг гэж тооцдог. Спец тодорхойгүй.
#  - Тоо гэдэг нь зөвхөн 0-9 уу, эсвэл unicode цифр (жишээ "٣", "²") уу?
#                str.isdigit() нь "²"-ийг ч тоо гэж тооцдог. Тодорхойгүй.
#  - Хоосон зай бүхий нууц үг ("abc 1234"): тусгай тэмдэгтийн дүрэм байхгүй.
#  - None / str биш оролт: хүлээгдэх үйлдэл тодорхойгүй.


def test_email_R2_ambiguous_leading_dot_domain_accepted_by_literal_spec():
    # Тодорхойгүй: Дүрэм 2 үгчлэн "дор хаяж нэг '.'"; биелж байгаа тул True
    assert is_valid_email("a@.com") is True


def test_email_R4_ambiguous_uppercase_test_com_rejected():
    # Тодорхойгүй: домэйн том жижгийг ялгадаггүй тул TEST.COM = test.com
    assert is_valid_email("A@TEST.COM") is False
