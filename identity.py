"""CRM access and session issuance for the offline office."""

import hmac
import json
import os
import re
import secrets
import time

import storage


BROWSER_TOKEN = re.compile(r"[A-Za-z0-9_-]{43}")
EMAIL_LOCAL = re.compile(r"[a-z0-9!#$%&'*+/=?^_`{|}~.-]{1,64}")
DOMAIN_LABEL = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?")


class AccessError(Exception):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


def normalized_email(value):
    if not isinstance(value, str) or len(value) > 254 or not value.isascii():
        raise storage.Invalid("email")
    email = value.strip().lower()
    local, _, domain = email.partition("@")
    labels = domain.split(".")
    if (not EMAIL_LOCAL.fullmatch(local) or local.startswith(".") or local.endswith(".") or ".." in local
            or len(labels) < 2 or any(not DOMAIN_LABEL.fullmatch(label) for label in labels)):
        raise storage.Invalid("email")
    return email


def lock_access(conn):
    # Serialize account edits with session issuance, including two admins acting concurrently.
    if conn.dialect == "sqlite":
        conn.execute("BEGIN IMMEDIATE")
        guard = conn.execute("SELECT id FROM office_identity_guard WHERE id=1").fetchone()
    else:
        guard = conn.execute("SELECT id FROM office_identity_guard WHERE id=1 FOR UPDATE").fetchone()
    if not guard:
        raise OSError("Office identity store is uninitialized")


def find_session(conn, token):
    if not token:
        return None
    return conn.execute("""
        SELECT sessions.user, sessions.csrf, office_users.role
        FROM sessions JOIN office_users ON office_users.email=sessions.user
        WHERE sessions.digest=? AND sessions.expires>?
    """, (storage.digest(token), int(time.time()))).fetchone()


def session(token):
    if not token:
        return None
    with storage.db() as conn:
        current = find_session(conn, token)
        return dict(current) if current else None


def configure_credentials():
    try:
        data = json.loads(os.environ["OFFICE_CREDENTIALS_JSON"])
        if not isinstance(data, dict) or not data:
            raise ValueError
        passwords = {}
        for email, password in data.items():
            email = normalized_email(email)
            if not email.endswith("@example.invalid") or email in passwords:
                raise ValueError
            if not isinstance(password, str) or not 12 <= len(password) <= 1024:
                raise ValueError
            passwords[email] = password.encode("utf-8")
        return passwords
    except (KeyError, ValueError):
        raise RuntimeError("Configure OFFICE_CREDENTIALS_JSON with unique example.invalid accounts and local passphrases.") from None


def bootstrap(passwords):
    email = os.environ.get("OFFICE_BOOTSTRAP_ADMIN", "")
    with storage.db() as conn:
        lock_access(conn)
        if conn.execute("SELECT 1 FROM office_users LIMIT 1").fetchone():
            return
        if email not in passwords:
            raise RuntimeError("Set OFFICE_BOOTSTRAP_ADMIN to a configured account for a new database.")
        conn.execute("INSERT INTO office_users (email,role) VALUES (?,?)", (email, "admin"))


def verify(passwords, email, password):
    expected = passwords.get(email)
    if expected is None:
        return False
    return hmac.compare_digest(expected, password.encode("utf-8"))


def create_session(email, previous_session=None):
    with storage.db() as conn:
        lock_access(conn)
        member = conn.execute("SELECT role FROM office_users WHERE email=?", (email,)).fetchone()
        if not member:
            raise AccessError("access_denied")
        now = int(time.time())
        token = secrets.token_urlsafe(32)
        csrf = secrets.token_urlsafe(32)
        conn.execute("DELETE FROM sessions WHERE expires<=? OR digest=?", (now, previous_session))
        conn.execute("INSERT INTO sessions (digest,user,csrf,expires) VALUES (?,?,?,?)",
                     (storage.digest(token), email, csrf, now + storage.SESSION_SECONDS))
    return token, {"user": email, "csrf": csrf, "role": member["role"]}


def require_admin(conn, token):
    actor = find_session(conn, token)
    if not actor or actor["role"] != "admin":
        raise AccessError("admin_required")
    return actor["user"]


def users(token):
    with storage.db() as conn:
        require_admin(conn, token)
        return [dict(row) for row in conn.execute("SELECT email,role FROM office_users ORDER BY email")]


def add_user(token, email, role, configured):
    email = normalized_email(email)
    if role not in ("admin", "member"):
        raise storage.Invalid("role")
    if email not in configured:
        raise storage.Invalid("unconfigured account")
    with storage.db() as conn:
        lock_access(conn)
        require_admin(conn, token)
        if conn.execute("SELECT 1 FROM office_users WHERE email=?", (email,)).fetchone():
            raise AccessError("user_exists")
        conn.execute("INSERT INTO office_users (email,role) VALUES (?,?)", (email, role))
    return {"email": email, "role": role}


def remove_user(token, email):
    email = normalized_email(email)
    with storage.db() as conn:
        lock_access(conn)
        if email == require_admin(conn, token):
            raise AccessError("self_remove")
        member = conn.execute("SELECT role FROM office_users WHERE email=?", (email,)).fetchone()
        if not member:
            raise AccessError("user_missing")
        if member["role"] == "admin":
            count = conn.execute("SELECT COUNT(*) AS total FROM office_users WHERE role='admin'").fetchone()["total"]
            if count <= 1:
                raise AccessError("last_admin")
        conn.execute("DELETE FROM sessions WHERE user=?", (email,))
        conn.execute("DELETE FROM office_users WHERE email=?", (email,))
