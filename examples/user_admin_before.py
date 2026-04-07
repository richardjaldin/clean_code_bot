"""
Intentional anti-pattern demo: a second god class for the Clean Code Bot.

Mixes auth, validation, persistence, session tokens, and random "business rules" in one type.
"""

from __future__ import annotations

import hashlib
import secrets
import sqlite3
from datetime import datetime, timezone
from typing import Optional


class UserAdminService:
    """God object: signup, login, password rules, DB, sessions, and audit logging."""

    def __init__(self, db_path: str = ":memory:") -> None:
        self._db_path = db_path
        self._conn = sqlite3.connect(db_path)
        self._conn.execute(
            "CREATE TABLE IF NOT EXISTS users ("
            "username TEXT PRIMARY KEY, email TEXT, password_hash TEXT, "
            "is_active INTEGER, login_count INTEGER, last_login_iso TEXT)"
        )
        self._conn.commit()
        self._sessions: dict[str, str] = {}
        self._audit: list[str] = []

    def _hash_pw(self, password: str) -> str:
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def register(
        self, username: str, email: str, password: str, password_again: str
    ) -> str:
        if password != password_again:
            return "mismatch"
        if len(password) < 4:
            return "weak"
        if "@" not in email:
            return "bad_email"
        h = self._hash_pw(password)
        try:
            self._conn.execute(
                "INSERT INTO users VALUES (?,?,?,?,?,?)",
                (username, email, h, 1, 0, ""),
            )
            self._conn.commit()
        except sqlite3.IntegrityError:
            return "exists"
        self._audit.append(f"register:{username}")
        return "ok"

    def login(self, username: str, password: str) -> Optional[str]:
        row = self._conn.execute(
            "SELECT password_hash, is_active, login_count FROM users WHERE username = ?",
            (username,),
        ).fetchone()
        if not row:
            self._audit.append(f"login_fail:{username}")
            return None
        pw_hash, active, count = row
        if not active:
            return None
        if self._hash_pw(password) != pw_hash:
            self._audit.append(f"login_fail:{username}")
            return None
        token = secrets.token_urlsafe(24)
        self._sessions[token] = username
        now = datetime.now(timezone.utc).isoformat()
        self._conn.execute(
            "UPDATE users SET login_count = ?, last_login_iso = ? WHERE username = ?",
            (count + 1, now, username),
        )
        self._conn.commit()
        self._audit.append(f"login_ok:{username}")
        return token

    def whoami(self, token: str) -> Optional[str]:
        return self._sessions.get(token)

    def deactivate(self, admin_token: str, target_user: str) -> bool:
        admin = self.whoami(admin_token)
        if not admin:
            return False
        self._conn.execute(
            "UPDATE users SET is_active = 0 WHERE username = ?", (target_user,)
        )
        self._conn.commit()
        self._audit.append(f"deactivate:{admin}->{target_user}")
        return True

    def dump_audit_and_sessions_to_stdout(self) -> None:
        print("SESSIONS", self._sessions)
        for line in self._audit:
            print("AUDIT", line)

    def export_user_row_as_dict(self, username: str) -> dict:
        row = self._conn.execute(
            "SELECT username, email, password_hash, is_active, login_count, last_login_iso "
            "FROM users WHERE username = ?",
            (username,),
        ).fetchone()
        if not row:
            return {}
        return {
            "username": row[0],
            "email": row[1],
            "password_hash": row[2],
            "is_active": bool(row[3]),
            "login_count": row[4],
            "last_login_iso": row[5],
        }

    def close(self) -> None:
        self._conn.close()


if __name__ == "__main__":
    svc = UserAdminService()
    print(svc.register("alice", "a@b.com", "secret", "secret"))
    tok = svc.login("alice", "secret")
    print("token", tok)
    svc.dump_audit_and_sessions_to_stdout()
    svc.close()
