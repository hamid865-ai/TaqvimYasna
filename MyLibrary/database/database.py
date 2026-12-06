import sqlite3
from pathlib import Path
from contextlib import contextmanager


class Database:
    def __init__(self, db_path, schema_path):
        self.db_path = Path(db_path)
        self.schema_path = Path(schema_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    def connect(self):
        connection = sqlite3.connect(str(self.db_path))
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def initialize(self):
        if not self.schema_path.is_file():
            raise FileNotFoundError(
                "فایل ساختار دیتابیس پیدا نشد: {}\n"
                "در نسخه نصب‌شده، پوشه database/schema.sql باید همراه برنامه بسته‌بندی شود."
                .format(self.schema_path)
            )
        schema = self.schema_path.read_text(encoding="utf-8")
        with self.connect() as connection:
            connection.executescript(schema)
            connection.commit()

    @contextmanager
    def session(self):
        connection = self.connect()
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def scalar(self, sql, params=()):
        with self.session() as connection:
            row = connection.execute(sql, params).fetchone()
            return row[0] if row else 0
