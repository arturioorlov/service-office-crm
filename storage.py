"""Durable enquiry intake, sessions and login limits."""

import hashlib
import json
import logging
import os
import re
import secrets
import stat
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

from database import DatabaseError, db, sqlite_fixture

def spool_path():
    value = os.environ.get("OFFICE_INGEST")
    return Path(value) if value else None


SESSION_SECONDS = 8 * 60 * 60
STATUSES = {"new", "in_progress", "done", "closed"}
SERVICES = {"general", "inspection", "repair", "installation", "maintenance", "other"}
REF = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}")
INTAKE_LIMIT = 32768
IMPORT_INTERVAL = 60
_import_lock = threading.Lock()
_last_import = float("-inf")
_spool_worker = None


class Invalid(ValueError):
    pass


class Conflict(Exception):
    pass


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def initialize():
    fixture = sqlite_fixture()
    if fixture is None:
        # The MariaDB schema must be applied before opening the database.
        with db() as conn:
            conn.execute("SELECT revision,note FROM leads LIMIT 0")
        return
    fixture.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with db() as conn:
        conn.execute("PRAGMA journal_mode=WAL")
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY, ref TEXT NOT NULL UNIQUE,
                created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
                language TEXT NOT NULL, service TEXT NOT NULL,
                name TEXT NOT NULL, phone TEXT NOT NULL, area TEXT NOT NULL,
                message TEXT NOT NULL, email TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL DEFAULT 'new', note TEXT NOT NULL DEFAULT '',
                revision INTEGER NOT NULL DEFAULT 1
            );
            CREATE INDEX IF NOT EXISTS leads_created ON leads(created_at DESC, id DESC);
            CREATE TABLE IF NOT EXISTS sessions (
                digest TEXT PRIMARY KEY, user TEXT NOT NULL, csrf TEXT NOT NULL,
                expires INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS attempts (
                bucket TEXT NOT NULL, stamp INTEGER NOT NULL
            );
            CREATE INDEX IF NOT EXISTS attempts_bucket ON attempts(bucket, stamp);
            CREATE INDEX IF NOT EXISTS sessions_user ON sessions(user);
            CREATE TABLE IF NOT EXISTS office_users (
                email TEXT PRIMARY KEY, role TEXT NOT NULL CHECK(role IN ('admin','member'))
            );
            CREATE TABLE IF NOT EXISTS office_identity_guard (id INTEGER PRIMARY KEY);
        """)
        conn.execute("BEGIN IMMEDIATE")
        conn.execute("INSERT OR IGNORE INTO office_identity_guard VALUES (1)")
        columns = {row["name"] for row in conn.execute("PRAGMA table_info(leads)")}
        if "revision" not in columns:
            conn.execute("ALTER TABLE leads ADD COLUMN revision INTEGER NOT NULL DEFAULT 1")


def checked_text(obj, key, limit, *, required=True):
    val = obj.get(key, "")
    if not isinstance(val, str) or len(val) > limit or "\x00" in val:
        raise Invalid(key)
    if required and not val.strip():
        raise Invalid(key)
    return val.strip()


def intake(conn, obj, expected_ref=None):
    if not isinstance(obj, dict):
        raise Invalid("object")
    ref = checked_text(obj, "reference", 80)
    if not REF.fullmatch(ref) or (expected_ref and ref != expected_ref):
        raise Invalid("reference")
    try:
        stamp = datetime.fromisoformat(checked_text(obj, "created_at", 48).replace("Z", "+00:00"))
        if stamp.tzinfo is None:
            raise Invalid("timezone")
        created = stamp.astimezone(timezone.utc).isoformat(timespec="seconds")
    except (ValueError, OverflowError):
        raise Invalid("created_at") from None
    locale = checked_text(obj, "locale", 2)
    service = checked_text(obj, "service", 40)
    if locale not in ("et", "ru", "en") or service not in SERVICES:
        raise Invalid("locale or service")
    fields = [checked_text(obj, key, limit) for key, limit in
              (("name", 160), ("phone", 64), ("location", 240), ("message", 4000))]
    duplicate = ("ON DUPLICATE KEY UPDATE id=id" if conn.dialect == "mariadb"
                 else "ON CONFLICT(ref) DO NOTHING")
    return conn.execute("""
        INSERT INTO leads (ref, created_at, updated_at, language, service, name, phone, area, message)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """ + duplicate, (ref, created, created, locale, service, *fields)).rowcount


def import_spool(*, force=False):
    global _last_import
    path = spool_path()
    if path is None:
        return 0
    with _import_lock:
        if not force and time.monotonic() - _last_import < 2:
            return 0
        inserted = 0
        with db() as conn, os.scandir(path) as entries:
            for item in entries:
                stem, ext = os.path.splitext(item.name)
                if ext != ".json" or not REF.fullmatch(stem):
                    continue
                if conn.execute("SELECT 1 FROM leads WHERE ref=?", (stem,)).fetchone():
                    continue
                try:
                    if not item.is_file(follow_symlinks=False):
                        continue
                    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
                    with os.fdopen(os.open(item.path, flags), "rb") as source:
                        if not stat.S_ISREG(os.fstat(source.fileno()).st_mode):
                            continue
                        raw = source.read(INTAKE_LIMIT + 1)
                    if len(raw) > INTAKE_LIMIT:
                        raise Invalid("size")
                    inserted += intake(conn, json.loads(raw), stem)
                except (ValueError, OSError, RecursionError):
                    # A single malformed file must not hide healthy requests or leak their contents.
                    logging.warning("Could not import one intake file")
        _last_import = time.monotonic()
        return inserted


def start_spool_importer():
    global _spool_worker
    if spool_path() is None:
        return

    def poll():
        while True:
            try:
                import_spool()
            except Exception as exc:
                logging.warning("Scheduled lead import failed (%s)", type(exc).__name__)
            time.sleep(IMPORT_INTERVAL)

    with _import_lock:
        if _spool_worker is None or not _spool_worker.is_alive():
            _spool_worker = threading.Thread(target=poll, name="lead-intake", daemon=True)
            _spool_worker.start()


def leads():
    import_spool()
    with db() as conn:
        return [dict(row) for row in conn.execute("SELECT * FROM leads ORDER BY created_at DESC, id DESC")]


def lead(lead_id, changes=None):
    with db() as conn:
        if changes is not None:
            if not isinstance(changes, dict) or changes.keys() - {"revision", "note", "status"}:
                raise Invalid("lead update")
            revision = changes.get("revision")
            if type(revision) is not int or not 1 <= revision < 2**63 - 1:
                raise Invalid("revision")
            fields = {}
            if "status" in changes:
                status = checked_text(changes, "status", 16)
                if status not in STATUSES:
                    raise Invalid("status")
                fields["status"] = status
            if "note" in changes:
                fields["note"] = checked_text(changes, "note", 8000, required=False)
            if not fields:
                raise Invalid("lead update")
            fields["updated_at"] = utc_now()
            assignments = ", ".join(k + "=?" for k in fields)
            update = conn.execute(f"UPDATE leads SET {assignments}, revision=revision+1 WHERE id=? AND revision=?",
                                  (*fields.values(), lead_id, revision))
            if not update.rowcount and conn.execute("SELECT 1 FROM leads WHERE id=?", (lead_id,)).fetchone():
                raise Conflict
        row = conn.execute("SELECT * FROM leads WHERE id=?", (lead_id,)).fetchone()
        return dict(row) if row else None


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def end_session(token):
    with db() as conn:
        conn.execute("DELETE FROM sessions WHERE digest=?", (digest(token),))


def reserve_attempt(user, client):
    # Reserve before credential validation so concurrent attempts count towards the limit.
    now = int(time.time())
    buckets = [("user:" + digest(user), 12), ("client:" + digest(client), 24)]
    with db() as conn:
        if conn.dialect == "mariadb":
            conn.execute("SELECT id FROM attempt_lock WHERE id=1 FOR UPDATE").fetchone()
        else:
            conn.execute("BEGIN IMMEDIATE")
        conn.execute("DELETE FROM attempts WHERE stamp<=?", (now - 600,))
        for key, limit in buckets:
            count = conn.execute("SELECT count(*) AS total FROM attempts WHERE bucket=?", (key,)).fetchone()["total"]
            if count >= limit:
                return None
        rowids = [conn.execute("INSERT INTO attempts(bucket, stamp) VALUES (?, ?)", (key, now)).lastrowid
                  for key, _ in buckets]
    return now, rowids


def release_attempt(reservation):
    # Release only this attempt. Other concurrent failures remain counted in both buckets.
    stamp, (user_id, client_id) = reservation
    with db() as conn:
        id_column = "id" if conn.dialect == "mariadb" else "rowid"
        conn.execute(f"DELETE FROM attempts WHERE stamp=? AND {id_column} IN (?,?)", (stamp, user_id, client_id))
