"""Тестовые данные: админ, 7 тренеров, тестовый клиент, 6 залов, 9 типов занятий,
расписание на неделю вперёд.

Пароль у всех демо-аккаунтов один — DEMO_PASSWORD из .env. Если он пустой, при создании аккаунтов
генерируется случайный пароль и печатается в консоль. Пароли в репозитории не хранятся.

Запуск вручную:
  python seed/seed.py           — заполнить пустую базу
  python seed/seed.py --extend  — добавить залы, тренеров и занятия в уже существующую
                                  базу (записи и аккаунты не трогаются)
"""
import os
import secrets
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))  # код сайта (db, catalog, app) лежит в src/

from werkzeug.security import generate_password_hash  # noqa: E402

from catalog import CLASS_HALL, CLASS_TYPES, HALLS, SCHEDULE_DAYS, plan_slots  # noqa: E402
from db import assign_handles, batch, batch_chunks, transaction  # noqa: E402

# (имя, email, роль)
USERS = [
    ("Админ", "admin@kbtu.kz", "admin"),
    ("Тренер Алия", "trainer@kbtu.kz", "trainer"),
    ("Клиент Данияр", "client@kbtu.kz", "client"),
    ("Тренер Мадина", "trainer2@kbtu.kz", "trainer"),
    ("Тренер Ерлан", "trainer3@kbtu.kz", "trainer"),
    ("Тренер Арман", "trainer4@kbtu.kz", "trainer"),
    ("Тренер Нурлан", "trainer5@kbtu.kz", "trainer"),
    ("Тренер Дана", "trainer6@kbtu.kz", "trainer"),
    ("Тренер Тимур", "trainer7@kbtu.kz", "trainer"),
]


def demo_password():
    """Пароль для новых демо-аккаунтов: DEMO_PASSWORD из .env.

    Если он пустой, генерируется случайный, печатается в консоль и запоминается в окружении
    до конца запуска, чтобы все аккаунты, созданные за этот запуск, получили один и тот же пароль.
    """
    pwd = os.environ.get("DEMO_PASSWORD", "").strip()
    if not pwd:
        pwd = os.environ["DEMO_PASSWORD"] = secrets.token_urlsafe(9)
        print(f"Пароль демо-аккаунтов / demo accounts password: {pwd}")
        print("  (DEMO_PASSWORD в .env пустой, поэтому пароль случайный. Запиши его или впиши свой в .env.)")
    return pwd


def seed(conn, days=7):
    """Идемпотентно добавляет пользователей, залы, типы и занятия на days дней вперёд.

    Уже существующие аккаунты не трогаются: их пароли не меняются.
    """
    emails = [u[1] for u in USERS]
    have = {r["email"] for r in conn.execute(
        "SELECT email FROM users WHERE email IN (%s)" % ",".join("?" * len(emails)), emails)}
    new_users = [u for u in USERS if u[1] not in have]
    # хеш считается долго (scrypt), поэтому один на всех и только если есть кого создавать
    pwd_hash = generate_password_hash(demo_password()) if new_users else None
    with transaction(conn):
        _seed(conn, new_users, pwd_hash, days)


def _seed(conn, new_users, pwd_hash, days):
    batch_chunks(conn, [
        *[("INSERT OR IGNORE INTO users (name, email, password_hash, role, email_verified) "
           "VALUES (?, ?, ?, ?, 1)", (name, email, pwd_hash, role))
          for name, email, role in new_users],
        *[("INSERT OR IGNORE INTO class_types (name, description, duration_min, default_capacity) "
           "VALUES (?, ?, ?, ?)", row) for row in CLASS_TYPES],
        *[("INSERT OR IGNORE INTO halls (name, description) VALUES (?, ?)", row) for row in HALLS],
    ])
    assign_handles(conn)

    # Старые занятия без зала привязываем к залу по типу занятия
    types = {r["name"]: r["id"] for r in conn.execute("SELECT id, name FROM class_types")}
    halls = {r["name"]: r["id"] for r in conn.execute("SELECT id, name FROM halls")}
    batch(conn, [("UPDATE slots SET hall_id = ? WHERE hall_id IS NULL AND class_type_id = ?",
                  (halls[hall], types[name])) for name, hall in CLASS_HALL.items()])

    today = date.today()
    batch_chunks(conn, plan_slots(conn, today + timedelta(days=1), today + timedelta(days=days)))


def seed_if_empty(conn):
    if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        seed(conn)
        return True
    return False


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(errors="replace")  # кириллица в консоли Windows
    except (AttributeError, ValueError):
        pass
    from app import app
    from db import get_db
    with app.app_context():
        if "--extend" in sys.argv:
            seed(get_db(), days=SCHEDULE_DAYS)
            print("Залы, тренеры и занятия добавлены")
        else:
            print("Данные добавлены" if seed_if_empty(get_db()) else
                  "База не пуста — пропуск (для добавления: python seed/seed.py --extend)")
