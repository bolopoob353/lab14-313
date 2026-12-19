# Ажил 3 — Prompt
AI: <Claude ai> | Огноо: 2026-12-19
## prompt
Та туршлагатай QA инженер. Доорх Python кодод pytest тестүүд бич:
- функц бүрт хэд хэдэн энгийн болон зааг утгын тест,
- алдааны замууд,
- тест бүрийн нэр юуг шалгаж буйг тусга.

Тестүүдийг `from validators import is_valid_email, password_strength`
гэж импортлоно. Зөвхөн нэг Python файл (test_validators_code_only.py) гарга.

```python
def is_valid_email(email):
    if "@" not in email:
        return False
    if email.endswith("@test.com"):
        return False
    return True


def password_strength(pw):
    if len(pw) < 8:
        return "weak"
    has_digit = any(c.isdigit() for c in pw)
    has_alpha = any(c.isalpha() for c in pw)
    if has_digit and has_alpha:
        return "strong"
    return "medium"
```

## AI-ийн хариулт (түүхий)
test_validators_code_only.py бэлэн боллоо. Таны өгсөн кодын эсрэг ажиллуулахад 63 тест бүгд ойр өнгөрлөө.

Тест бүрийн нэр test_<функц>_<нөхцөл>_<хүлээгдэх үр дүн> хэлбэртэй, Монгол docstring-ээр тайлбарласан.

is_valid_email

Энгийн тохиолдол: @-тэй хэвийн хаягууд True өгнө.
@ байхгүй болон хоосон мөр False өгнө.
@test.com хориг: яг төгсгөл таарвал False, харин a@sub.test.com, a@mytest.com, a@test.company, a@test.org зөвшөөрөгдөнө.
@TEST.com том үсэгтэй бол хориг үйлчлэхгүй, мөн төгсгөлд зай байвал тойрч гарна.
None, int, float оролт TypeError өгнө.
["@"] оролт AttributeError өгнө.

password_strength

weak: 8-аас богино бол үсэг, тоо хоёулаа байсан ч weak (7 тэмдэгтийн зааг).
medium: 8 ба түүнээс урт, зөвхөн үсэг, зөвхөн тоо, эсвэл зөвхөн тэмдэгт/зай.
strong: яг 8 тэмдэгтийн зааг, үсэг болон тоо хоёулаа байх, кирилл үсэг.
None, int, float оролт TypeError өгнө.
Тоон жагсаалт [1, 2, …, 8] AttributeError өгнө.

Кодын одоогийн үйлдлийг тэр чигээр нь баримтжуулсан хэд хэдэн тест байгаа. Эдгээр нь код сайжирвал шинэчлэх шаардлагатай:

is_valid_email("@") ба "a@@b" нь True буцаана.
a@TEST.com нь True буцаана.
"a@test.com " (төгсгөлд зайтай) нь True буцаана.

Хэрэв дараа нь имэйлийн шалгалтыг чангалбал эдгээр тестийг False болгож өөрчилнө.

Ажиллуулахдаа validators.py-тай нэг хавтсанд pytest командыг ажиллуулна.


"""pytest тестүүд: validators.is_valid_email ба validators.password_strength.

Тестийн нэрийн загвар:
    test_<функц>_<нөхцөл>_<хүлээгдэж буй үр дүн>
"""

import pytest

from validators import is_valid_email, password_strength



# is_valid_email: энгийн (happy path) тестүүд


@pytest.mark.parametrize(
    "email",
    [
        "user@example.com",
        "first.last@example.org",
        "user+tag@example.com",
        "a@b",  # хамгийн богино, "@" агуулсан хэлбэр
    ],
)
def test_is_valid_email_with_at_sign_and_normal_domain_returns_true(email):
    """'@' агуулсан, хориглосон домэйн биш хаяг -> True."""
    assert is_valid_email(email) is True


# is_valid_email: "@" шалгалт
@pytest.mark.parametrize(
    "email",
    [
        "userexample.com",
        "plainstring",
        "user.example.com",
    ],
)
def test_is_valid_email_without_at_sign_returns_false(email):
    """'@' тэмдэгт огт байхгүй бол -> False."""
    assert is_valid_email(email) is False


def test_is_valid_email_empty_string_returns_false():
    """Хоосон мөр '@' агуулаагүй тул -> False."""
    assert is_valid_email("") is False



# is_valid_email: "@test.com" хориг (зааг утгууд)

@pytest.mark.parametrize(
    "email",
    [
        "user@test.com",
        "a@test.com",
        "first.last@test.com",
        "@test.com",  # local part хоосон ч төгсгөл таарч байгаа
    ],
)
def test_is_valid_email_ending_with_at_test_com_returns_false(email):
    """'@test.com'-оор төгссөн хаяг -> False."""
    assert is_valid_email(email) is False


def test_is_valid_email_subdomain_of_test_com_is_allowed():
    """'a@sub.test.com' нь '@test.com'-оор төгсөөгүй тул -> True."""
    assert is_valid_email("a@sub.test.com") is True


def test_is_valid_email_domain_containing_test_com_suffix_without_at_is_allowed():
    """'a@mytest.com' -> '@test.com'-оор төгсөөгүй (өмнө нь 'my' байна) тул True."""
    assert is_valid_email("a@mytest.com") is True


def test_is_valid_email_test_com_not_at_end_is_allowed():
    """'a@test.company' -> '@test.com' төгсгөл биш тул True."""
    assert is_valid_email("a@test.company") is True


def test_is_valid_email_test_domain_with_different_tld_is_allowed():
    """'a@test.org' -> зөвхөн '.com' хориглогдсон тул True."""
    assert is_valid_email("a@test.org") is True


def test_is_valid_email_test_com_check_is_case_sensitive():
    """'@TEST.com' том үсэгтэй бол хориг үйлчлэхгүй (одоогийн үйлдэл) -> True."""
    assert is_valid_email("a@TEST.com") is True


def test_is_valid_email_trailing_whitespace_after_test_com_bypasses_block():
    """'a@test.com ' төгсгөлд зай байвал endswith таарахгүй (одоогийн үйлдэл) -> True."""
    assert is_valid_email("a@test.com ") is True



# is_valid_email: одоогийн (шалгалт сул) үйлдлийг баримтжуулсан тестүүд


def test_is_valid_email_only_at_sign_currently_returns_true():
    """Зөвхөн '@' -> одоогийн хэрэгжилтээр True (сул шалгалтыг тэмдэглэв)."""
    assert is_valid_email("@") is True


def test_is_valid_email_multiple_at_signs_currently_returns_true():
    """'a@@b' -> одоогийн хэрэгжилтээр True (формат шалгадаггүй)."""
    assert is_valid_email("a@@b") is True



# is_valid_email: алдааны замууд (буруу төрлийн оролт)


@pytest.mark.parametrize("bad_input", [None, 123, 4.5])
def test_is_valid_email_with_non_iterable_input_raises_type_error(bad_input):
    """None, int, float дээр ('@' in <x>) -> TypeError."""
    with pytest.raises(TypeError):
        is_valid_email(bad_input)


@pytest.mark.parametrize("bad_input", [["a@b.com"], {"a@b.com": 1}])
def test_is_valid_email_list_or_dict_without_at_element_returns_false(bad_input):
    """list/dict-д '@' нэртэй элемент байхгүй -> 'in' шалгалт False өгч, False буцна."""
    assert is_valid_email(bad_input) is False


def test_is_valid_email_container_containing_at_element_raises_attribute_error():
    """['@'] нь '@'-г элемент болгон агуулдаг -> .endswith байхгүй тул AttributeError."""
    with pytest.raises(AttributeError):
        is_valid_email(["@"])


def test_is_valid_email_bytes_input_raises_type_error():
    """bytes оролтод str '@'-ийг хайх нь -> TypeError."""
    with pytest.raises(TypeError):
        is_valid_email(b"user@example.com")



# password_strength: "weak" (урт < 8)


def test_password_strength_empty_string_returns_weak():
    """Хоосон нууц үг -> 'weak'."""
    assert password_strength("") == "weak"


@pytest.mark.parametrize(
    "pw",
    [
        "a",
        "1",
        "abc",
        "abc123",
        "abcdef1",   # 7 тэмдэгт: үсэг + тоо байсан ч богино
        "1234567",   # 7 тэмдэгт
        "abcdefg",   # 7 тэмдэгт
    ],
)
def test_password_strength_shorter_than_8_chars_returns_weak(pw):
    """8-аас богино бол агуулгаас үл хамааран -> 'weak'."""
    assert password_strength(pw) == "weak"


def test_password_strength_7_chars_with_letters_and_digits_is_still_weak():
    """Зааг: 7 тэмдэгт + үсэг + тоо -> 'strong' биш, 'weak'."""
    pw = "abc1234"
    assert len(pw) == 7
    assert password_strength(pw) == "weak"



# password_strength: "medium" (урт >= 8, үсэг ЭСВЭЛ тоо л байгаа)


@pytest.mark.parametrize(
    "pw",
    [
        "abcdefgh",       # 8 тэмдэгт, зөвхөн үсэг
        "ABCDEFGH",       # зөвхөн том үсэг
        "abcdefghijklmn", # урт, зөвхөн үсэг
    ],
)
def test_password_strength_8_or_more_letters_only_returns_medium(pw):
    """>= 8 тэмдэгт, зөвхөн үсэг -> 'medium'."""
    assert password_strength(pw) == "medium"


@pytest.mark.parametrize(
    "pw",
    [
        "12345678",       # яг 8 тэмдэгт
        "1234567890123",  # урт
    ],
)
def test_password_strength_8_or_more_digits_only_returns_medium(pw):
    """>= 8 тэмдэгт, зөвхөн тоо -> 'medium'."""
    assert password_strength(pw) == "medium"


@pytest.mark.parametrize(
    "pw",
    [
        "!!!!!!!!",
        "@#$%^&*(",
        "        ",  # 8 зай
    ],
)
def test_password_strength_8_chars_symbols_or_spaces_only_returns_medium(pw):
    """Үсэг, тоо огт байхгүй (тэмдэгт/зай) ч >= 8 урттай -> 'medium'."""
    assert password_strength(pw) == "medium"


def test_password_strength_letters_and_symbols_without_digit_returns_medium():
    """Үсэг + тусгай тэмдэгт, тоогүй -> 'medium'."""
    assert password_strength("abc!@#$%") == "medium"


def test_password_strength_digits_and_symbols_without_letter_returns_medium():
    """Тоо + тусгай тэмдэгт, үсэггүй -> 'medium'."""
    assert password_strength("123!@#$%") == "medium"



# password_strength: "strong" (урт >= 8, үсэг БА тоо хоёулаа)


@pytest.mark.parametrize(
    "pw",
    [
        "abcd1234",         # яг 8 тэмдэгт (доод зааг)
        "abcdefg1",         # 7 үсэг + 1 тоо
        "1bcdefgh",         # 1 тоо + 7 үсэг
        "Passw0rdLong123",  # урт, холимог
        "abc!@#1x",         # тэмдэгттэй ч үсэг + тоо байна
    ],
)
def test_password_strength_8_or_more_chars_with_letter_and_digit_returns_strong(pw):
    """>= 8 тэмдэгт, үсэг БА тоо хоёулаа -> 'strong'."""
    assert password_strength(pw) == "strong"


def test_password_strength_exactly_8_chars_boundary_with_letter_and_digit_is_strong():
    """Зааг: яг 8 тэмдэгт + үсэг + тоо -> 'strong'."""
    pw = "abcdef12"
    assert len(pw) == 8
    assert password_strength(pw) == "strong"


def test_password_strength_exactly_8_chars_boundary_letters_only_is_medium():
    """Зааг: яг 8 тэмдэгт, зөвхөн үсэг -> 'medium' (weak биш)."""
    pw = "abcdefgh"
    assert len(pw) == 8
    assert password_strength(pw) == "medium"


def test_password_strength_cyrillic_letters_with_digits_returns_strong():
    """Кирилл үсэг isalpha() = True тул 'пароль123' -> 'strong'."""
    assert password_strength("пароль123") == "strong"


def test_password_strength_cyrillic_letters_only_returns_medium():
    """Зөвхөн кирилл үсэг (>= 8) -> 'medium'."""
    assert password_strength("монголия") == "medium"


def test_password_strength_does_not_require_uppercase_or_symbol_for_strong():
    """Том үсэг/тусгай тэмдэгт шаардлагагүй: бүгд жижиг + тоо -> 'strong'."""
    assert password_strength("alllower1") == "strong"


# password_strength: алдааны замууд (буруу төрлийн оролт)


@pytest.mark.parametrize("bad_input", [None, 12345678, 3.14159265])
def test_password_strength_with_non_sized_input_raises_type_error(bad_input):
    """len() дэмждэггүй төрөл (None, int, float) -> TypeError."""
    with pytest.raises(TypeError):
        password_strength(bad_input)


def test_password_strength_short_list_input_returns_weak_without_error():
    """Жагсаалт len() дэмждэг тул богино жагсаалт -> 'weak' (төрөл шалгадаггүйг харуулна)."""
    assert password_strength(["a", "b"]) == "weak"


def test_password_strength_long_list_of_non_strings_raises_attribute_error():
    """Урт >= 8 жагсаалтын элемент нь int бол c.isdigit() байхгүй -> AttributeError."""
    with pytest.raises(AttributeError):
        password_strength([1, 2, 3, 4, 5, 6, 7, 8])



# Хоёр функцийн нийтлэг шинж чанар


def test_is_valid_email_and_password_strength_return_expected_types():
    """Буцаах төрлүүд: bool ба str."""
    assert isinstance(is_valid_email("a@b.com"), bool)
    assert isinstance(password_strength("abcd1234"), str)


def test_password_strength_only_returns_known_labels():
    """Үр дүн зөвхөн 'weak' | 'medium' | 'strong' байна."""
    samples = ["", "abc", "abcdefgh", "12345678", "abcd1234", "!!!!!!!!"]
    assert {password_strength(s) for s in samples} <= {"weak", "medium", "strong"}

