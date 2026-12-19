#!/usr/bin/env python3
"""
Лаб 14, Ажил 5: өгөгдлийн чанарын дүрэмд суурилсан шалгалт.

Ажиллуулах:  python3 check_staff.py staff.csv units.csv
Спецификаци: DATA_DICTIONARY.md

Функц бүр [(мөрийн_дугаар, шалтгаан), ...] жагсаалт буцаана.
Шалтгаан нь богино дүрмийн код байна (жишээ: "U1" эсвэл "U1 яг ижил мөр").
Нэг мөр нэг хэмжүүрт хэд хэдэн шалтгаантай байж болно. ДҮГНЭЛТ хэсэгт мөрийг
нэг л удаа тоолно.

Зөвхөн Python стандарт сан хэрэглэхэд хангалттай (csv, re, datetime, collections).
"""
import csv
import re
import sys
from collections import Counter
from datetime import date

AS_OF = date(2026, 9, 1)


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


# ------------------------------------------------------------------ туслах
REQUIRED = ["staff_id", "lastname", "firstname", "unit_id", "unit_name",
            "job_title", "education", "email", "hire_date", "updated_at"]
OPTIONAL = ["ext_phone", "room"]
PLACEHOLDERS = {"", "-", "0", "мэдээлэл байхгүй"}
JOBS = {"Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш",
        "Мэргэжилтэн", "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч",
        "Инженер", "Менежер"}
EDUCATION = {"Бакалавр", "Магистр", "Доктор"}
CYRILLIC_NAME = re.compile(r"^[А-Яа-яЁёӨөҮү-]+$")
EMAIL_ONE = re.compile(r"^[^@\s,;]+@[^@\s,;]+\.[^@\s,;]+$")


def is_placeholder(value):
    """Хоосон, зөвхөн зай, '-', '0', 'мэдээлэл байхгүй' (латин 'v'-тэй хувилбар орно)."""
    v = (value or "").strip().lower().replace("v", "ү")  # латин v -> кирилл ү
    return v in PLACEHOLDERS


def parse_date(value):
    """'YYYY-MM-DD' зөв огноо бол date, эс бөгөөс None."""
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value or ""):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    """U1 яг ижил мөр; U2 нэг staff_id өөр овог/нэртэй хүнд (доод мөр зөрчил)."""
    found = []
    seen = set()
    owner = {}  # staff_id -> (lastname, firstname) эхний мөрийнх
    for n, r in rows:
        key = tuple(r.values())
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))
        seen.add(key)
        sid, who = r["staff_id"], (r["lastname"], r["firstname"])
        if sid in owner and owner[sid] != who:
            found.append((n, "U2 staff_id өөр хүнд олгогдсон"))
        owner.setdefault(sid, who)
    return found


# ------------------------------------------------------------------ Completeness
def check_completeness(rows):
    """C1 заавал талбар хоосон/орлуулагч; C2 заавал биш талбарт орлуулагч утга."""
    found = []
    for n, r in rows:
        for f in REQUIRED:
            if is_placeholder(r[f]):
                found.append((n, f"C1 {f} дутуу/орлуулагч"))
        for f in OPTIONAL:
            v = r[f].strip()
            if v != "" and is_placeholder(v):  # хоосон бол зөвшөөрнө, орлуулагч бол зөрчил
                found.append((n, f"C2 {f} орлуулагч утга"))
    return found


# ------------------------------------------------------------------ Validity
def check_validity(rows):
    """Формат шалгалтыг зөвхөн ҮТГА БАЙГАА (орлуулагч биш) үед хийнэ."""
    found = []
    for n, r in rows:
        def present(f):
            return not is_placeholder(r[f])
        if present("staff_id") and not re.fullmatch(r"S\d{5}", r["staff_id"]):
            found.append((n, "V1 staff_id формат"))
        if present("email") and not EMAIL_ONE.match(r["email"]):
            found.append((n, "V2 email формат/нэг нүдэнд олон хаяг"))
        if present("ext_phone") and not re.fullmatch(r"\d{4}", r["ext_phone"]):
            found.append((n, "V3 ext_phone 4 орон биш"))
        if present("room") and not re.fullmatch(r"\d{3}[а-яёөү]?", r["room"]):
            found.append((n, "V4 room формат"))
        if present("hire_date"):
            d = parse_date(r["hire_date"])
            if d is None:
                found.append((n, "V5 hire_date формат"))
            elif d > AS_OF:
                found.append((n, "V6 hire_date as-of-оос хойш"))
        if present("updated_at") and parse_date(r["updated_at"]) is None:
            found.append((n, "V7 updated_at формат"))
    return found


# ------------------------------------------------------------------ Consistency
def check_consistency(rows):
    """Бичиг үсэг, зай, ангилал (толийн Хэмжүүрүүд хүснэгт)."""
    found = []
    for n, r in rows:
        for f in ("lastname", "firstname"):
            v = r[f]
            if is_placeholder(v):
                continue
            if v != v.strip() or "  " in v or " " in v.strip():
                found.append((n, f"CS1 {f} илүү зай"))
            elif not CYRILLIC_NAME.match(v):
                found.append((n, f"CS2 {f} кирилл биш тэмдэгт"))
        if not is_placeholder(r["job_title"]) and r["job_title"] not in JOBS:
            found.append((n, "CS3 job_title жагсаалтаас гадуур"))
        if not is_placeholder(r["education"]) and r["education"] not in EDUCATION:
            found.append((n, "CS4 education жагсаалтаас гадуур"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    """units = {"U01": "Компьютерийн ухааны тэнхим", ...}"""
    found = []
    for n, r in rows:
        uid, name = r["unit_id"], r["unit_name"]
        if is_placeholder(uid):
            continue
        if uid not in units:
            found.append((n, "A1 unit_id units.csv-д байхгүй"))
        elif not is_placeholder(name) and name != units[uid]:
            found.append((n, "A2 unit_name лавлахтай таарахгүй"))
    return found


# ------------------------------------------------------------------ Timeliness
STALE_BEFORE = date(2024, 9, 1)


def check_timeliness(rows):
    """T1 updated_at < 2024-09-01 (яг 2024-09-01 нь хуучирсан БИШ)."""
    found = []
    for n, r in rows:
        d = parse_date(r["updated_at"])
        if d is not None and d < STALE_BEFORE:
            found.append((n, "T1 updated_at хуучирсан"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд."""
    counts = Counter(tuple(r[q] for q in qi) for _, r in rows)
    return [n for n, r in rows if counts[tuple(r[q] for q in qi)] == 1]
# ======================================================== өөрчлөх шаардлагагүй
DIMENSIONS = [
    ("Uniqueness", check_uniqueness), ("Completeness", check_completeness),
    ("Validity", check_validity), ("Consistency", check_consistency),
    ("Accuracy", check_accuracy), ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {r["unit_id"]: r["unit_name"] for _, r in load(units_path)}
    total, summary = len(rows), {}
    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)
        print(f"\n== {dim} ==")
        for n, why in found:
            print(f"  Мөр {n}: {why}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, _ in DIMENSIONS:
        b = summary[dim]
        print(f"{dim:<14}{b:>15}{100 * (total - b) / total:>8.1f}%")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv")
    run(sys.argv[1], sys.argv[2])
