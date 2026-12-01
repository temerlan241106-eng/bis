"""Тестовые данные: пользователи, 5 залов, 9 типов занятий, 7 тренеров,
расписание на неделю вперёд.

Запуск вручную:
  python seed/seed.py           — заполнить пустую базу
  python seed/seed.py --extend  — добавить залы, тренеров и занятия в уже существующую
                                  базу (записи и аккаунты не трогаются)
"""
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))  # код сайта (db, catalog, app) лежит в src/

from werkzeug.security import generate_password_hash  # noqa: E402

from catalog import CLASS_HALL, CLASS_TYPES, HALLS, SCHEDULE_DAYS, plan_slots  # noqa: E402
from db import assign_handles, batch, batch_chunks, transaction  # noqa: E402

USERS = [
    ("Админ", "admin@kbtu.kz", "Admin12345", "admin"),
    ("Тренер Алия", "trainer@kbtu.kz", "Trainer12345", "trainer"),
    ("Клиент Данияр", "client@kbtu.kz", "Client12345", "client"),
    ("Тренер Мадина", "trainer2@kbtu.kz", "Trainer12345", "trainer"),
    ("Тренер Ерлан", "trainer3@kbtu.kz", "Trainer12345", "trainer"),
    ("Тренер Арман", "trainer4@kbtu.kz", "Trainer12345", "trainer"),
    ("Тренер Нурлан", "trainer5@kbtu.kz", "Trainer12345", "trainer"),
    ("Тренер Дана", "trainer6@kbtu.kz", "Trainer12345", "trainer"),
    ("Тренер Тимур", "trainer7@kbtu.kz", "Trainer12345", "trainer"),
]


def seed(conn, days=7):
    """Идемпотентно добавляет пользователей, залы, типы и занятия на days дней вперёд."""
    # хеш считается долго (scrypt), поэтому по одному на каждый разный пароль
    hashes = {pwd: generate_password_hash(pwd) for pwd in {u[2] for u in USERS}}
    with transaction(conn):
        _seed(conn, hashes, days)


def _seed(conn, hashes, days):
    batch_chunks(conn, [
        *[("INSERT OR IGNORE INTO users (name, email, password_hash, role, email_verified) "
           "VALUES (?, ?, ?, ?, 1)", (name, email, hashes[pwd], role))
          for name, email, pwd, role in USERS],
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
    from app import app
    from db import get_db
    with app.app_context():
        if "--extend" in sys.argv:
            seed(get_db(), days=SCHEDULE_DAYS)
            print("Залы, тренеры и занятия добавлены")
        else:
            print("Данные добавлены" if seed_if_empty(get_db()) else
                  "База не пуста — пропуск (для добавления: python seed/seed.py --extend)")
