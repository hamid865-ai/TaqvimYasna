# -*- coding: utf-8 -*-
"""Local account authentication for HomeLib. Compatible with Python 3.8."""
import hashlib
import hmac
import os
import binascii

DEFAULT_ITERATIONS = 180000


def _password_parts(password, salt_hex, iterations):
    salt = binascii.unhexlify(salt_hex.encode("ascii"))
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, int(iterations)
    )


class AuthService:
    def __init__(self, database):
        self.db = database

    def user_count(self):
        return self.db.scalar("SELECT COUNT(*) FROM Users")

    def create_user(self, username, display_name, password, role="user"):
        username = (username or "").strip()
        display_name = (display_name or "").strip()
        if len(username) < 3:
            raise ValueError("نام کاربری باید حداقل ۳ نویسه باشد.")
        if len(password or "") < 6:
            raise ValueError("گذرواژه باید حداقل ۶ نویسه باشد.")
        if not display_name:
            raise ValueError("نام نمایشی را وارد کنید.")
        if role not in ("admin", "user"):
            role = "user"
        salt = binascii.hexlify(os.urandom(16)).decode("ascii")
        digest = binascii.hexlify(
            _password_parts(password, salt, DEFAULT_ITERATIONS)
        ).decode("ascii")
        with self.db.session() as c:
            cur = c.execute(
                """INSERT INTO Users
                   (Username,DisplayName,PasswordHash,PasswordSalt,PasswordIterations,Role)
                   VALUES(?,?,?,?,?,?)""",
                (username, display_name, digest, salt, DEFAULT_ITERATIONS, role)
            )
            user_id = cur.lastrowid
        return self.get_user(user_id)

    def get_user(self, user_id):
        with self.db.session() as c:
            row = c.execute(
                """SELECT UserID,Username,DisplayName,Role,IsActive,CreatedAt
                   FROM Users WHERE UserID=?""", (user_id,)
            ).fetchone()
        return dict(row) if row else None

    def authenticate(self, username, password):
        with self.db.session() as c:
            row = c.execute(
                """SELECT * FROM Users WHERE Username=? COLLATE NOCASE
                   AND IsActive=1""", ((username or "").strip(),)
            ).fetchone()
        if not row:
            return None
        try:
            actual = binascii.hexlify(_password_parts(
                password or "", row["PasswordSalt"], row["PasswordIterations"]
            )).decode("ascii")
        except Exception:
            return None
        if not hmac.compare_digest(actual, row["PasswordHash"]):
            return None
        return {
            "UserID": row["UserID"],
            "Username": row["Username"],
            "DisplayName": row["DisplayName"],
            "Role": row["Role"],
            "IsActive": row["IsActive"],
        }

    def list_users(self):
        with self.db.session() as c:
            rows = c.execute(
                """SELECT UserID,Username,DisplayName,Role,IsActive,CreatedAt
                   FROM Users ORDER BY DisplayName"""
            ).fetchall()
        return [dict(r) for r in rows]

    def set_active(self, user_id, active):
        with self.db.session() as c:
            c.execute("UPDATE Users SET IsActive=? WHERE UserID=?",
                      (1 if active else 0, user_id))

    def change_password(self, user_id, password):
        if len(password or "") < 6:
            raise ValueError("گذرواژه باید حداقل ۶ نویسه باشد.")
        salt = binascii.hexlify(os.urandom(16)).decode("ascii")
        digest = binascii.hexlify(
            _password_parts(password, salt, DEFAULT_ITERATIONS)
        ).decode("ascii")
        with self.db.session() as c:
            c.execute(
                """UPDATE Users SET PasswordHash=?,PasswordSalt=?,PasswordIterations=?
                   WHERE UserID=?""",
                (digest, salt, DEFAULT_ITERATIONS, user_id)
            )

    def claim_legacy_records(self, user_id):
        """Attach old anonymous reading/review entries to the first administrator once."""
        with self.db.session() as c:
            done = c.execute(
                "SELECT SettingValue FROM Settings WHERE SettingKey='legacy_user_migrated'"
            ).fetchone()
            if done and done[0] == "1":
                return
            c.execute("UPDATE ReadingSessions SET UserID=? WHERE UserID IS NULL", (user_id,))
            c.execute("UPDATE Reviews SET UserID=? WHERE UserID IS NULL", (user_id,))
            c.execute(
                """INSERT OR REPLACE INTO Settings(SettingKey,SettingValue)
                   VALUES('legacy_user_migrated','1')"""
            )
