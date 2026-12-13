import sqlite3
from contextlib import contextmanager
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR.parent / "navigator.db"


@contextmanager
def get_db():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def init_db():
    schema = (BASE_DIR / "schema.sql").read_text(
        encoding="utf-8"
    )

    with get_db() as db:
        db.executescript(schema)


if __name__ == "__main__":
    init_db()
    print("Database initialized successfully.")