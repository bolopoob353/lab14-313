import csv
import sys
import re
from collections import defaultdict

def is_valid_email(email: str) -> bool:
    """И-мэйл хаягийн форматыг шалгах"""
    # Жишээ нь: text@domain.tld форматтай эсэх
    pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    return bool(re.match(pattern, email))

def main():
    # 1. Файлын нэрийг аргументаар авах
    if len(sys.argv) < 2:
        print("Хэрэглэх заавар: python3 check_data.py <файл.csv>")
        sys.exit(1)

    filename = sys.argv[1]

    try:
        with open(filename, mode="r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
    except FileNotFoundError:
        print(f"Алдаа: '{filename}' файл олдсонгүй.")
        sys.exit(1)
    except Exception as e:
        print(f"Файл уншихад алдаа гарлаа: {e}")
        sys.exit(1)

    issues = 0
    email_rows = defaultdict(list)

    # 2. Мөрийн тоог шалгах (20 байх ёстой)
    if len(rows) != 20:
        print(f"Мөрийн тооны алдаа: 20 байх ёстой боловч {len(rows)} мөр байна.")
        issues += 1

    # 3. Мөр бүрээр гүйж шалгах (Толгой нь 1-р мөр, эхний өгөгдөл нь 2-р мөр)
    for row_num, row in enumerate(rows, start=2):
                # Хоосон талбар шалгах
        for field, value in row.items():
            if field is None:
                # Толгойноос илүү багана байвал DictReader түлхүүрийг None болгодог
                print(f"Мөр {row_num}: толгойноос илүү багана байна")
                issues += 1
            elif value is None or value.strip() == "":
                # Дутуу багана эсвэл хоосон утга
                print(f"Мөр {row_num}: '{field}' талбар хоосон байна")
                issues += 1

        # И-мэйл шалгах (давхардал цуглуулах + формат шалгах)
        email = (row.get("email") or "").strip()
        if email:
            # Том, жижиг үсгийг ялгахгүйгээр давхардал тоолоход lower() ашиглав
            email_rows[email.lower()].append(row_num)
            if not is_valid_email(email):
                print(f"Мөр {row_num}: email={email} — и-мэйлийн формат буруу")
                issues += 1

        # Насны муж шалгах
        age_raw = (row.get("age") or "").strip()
        if age_raw:
            try:
                age = int(age_raw)
                if not (0 < age < 120):
                    print(f"Мөр {row_num}: age={age} — мужаас гадуур")
                    issues += 1
            except ValueError:
                print(f"Мөр {row_num}: age={age_raw} — нас тоо биш")
                issues += 1

    # 4. И-мэйл давхардал хэвлэх
    for email, row_nums in email_rows.items():
        if len(row_nums) > 1:
            nums_str = ", ".join(map(str, row_nums))
            print(f"Мөр {nums_str}: {email} давхардсан")
            issues += 1

    # 5. Төгсгөлд нийт дүнг хэвлэх
    if issues == 0:
        print("Асуудал олдсонгүй")
    else:
        print(f"Нийт {issues} асуудал")

if __name__ == "__main__":
    main()
