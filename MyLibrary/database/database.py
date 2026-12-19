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
            self._migrate(connection)
            connection.commit()
        # Add the bundled Persian starter catalog without replacing or editing
        # any existing user-owned book records.
        from database.catalog_seed import seed_catalog
        seed_catalog(self)

    @staticmethod
    def _columns(connection, table):
        return [row[1] for row in connection.execute('PRAGMA table_info("%s")' % table)]

    def _migrate(self, connection):
        # Additive migrations preserve existing library records and old installations.
        additions = {
            "ReadingSessions": [
                ("UserID", "INTEGER REFERENCES Users(UserID)"),
                ("DurationSeconds", "INTEGER NOT NULL DEFAULT 0"),
                ("StartedAt", "TEXT"),
                ("EndedAt", "TEXT")
            ],
            "Reviews": [("UserID", "INTEGER REFERENCES Users(UserID)")]
        }
        for table, fields in additions.items():
            existing = self._columns(connection, table)
            for name, definition in fields:
                if name not in existing:
                    connection.execute(
                        'ALTER TABLE "%s" ADD COLUMN "%s" %s' %
                        (table, name, definition)
                    )
        connection.execute("""CREATE TABLE IF NOT EXISTS StudyExclusions (
            ExclusionID INTEGER PRIMARY KEY AUTOINCREMENT,
            UserID INTEGER NOT NULL REFERENCES Users(UserID) ON DELETE CASCADE,
            BookID INTEGER NOT NULL REFERENCES Books(BookID) ON DELETE CASCADE,
            ExcludedAt TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(UserID, BookID)
        )""")
        connection.execute("CREATE INDEX IF NOT EXISTS IX_StudyExclusions_UserBook ON StudyExclusions(UserID,BookID)")
        connection.execute("CREATE INDEX IF NOT EXISTS IX_ReadingSessions_User ON ReadingSessions(UserID)")
        connection.execute("CREATE INDEX IF NOT EXISTS IX_QuizAttempts_User ON QuizAttempts(UserID)")
        connection.execute("CREATE INDEX IF NOT EXISTS IX_UserBookProgress_User ON UserBookProgress(UserID)")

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
