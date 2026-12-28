"""Office data connections. SQLite is available only for explicitly named local fixtures."""

import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

try:
    import pymysql
except ImportError:
    pymysql = None

DatabaseError = (sqlite3.DatabaseError,) + ((pymysql.MySQLError,) if pymysql else ())


def sqlite_fixture():
    path = os.environ.get("OFFICE_DB")
    return Path(path) if path else None


class SQLiteConnection(sqlite3.Connection):
    dialect = "sqlite"


class MariaConnection:
    dialect = "mariadb"

    def __init__(self, connection):
        self.raw = connection

    def execute(self, sql, values=()):
        cursor = self.raw.cursor()
        cursor.execute(sql.replace("?", "%s"), values or None)
        return cursor


@contextmanager
def db():
    fixture = sqlite_fixture()
    if fixture is not None:
        conn = sqlite3.connect(fixture, timeout=8, factory=SQLiteConnection)
        conn.row_factory = sqlite3.Row
        try:
            with conn:
                yield conn
        finally:
            conn.close()
        return

    if pymysql is None:
        raise RuntimeError("MariaDB client is required")
    from pymysql.cursors import DictCursor

    settings = {
        "user": os.environ["OFFICE_DB_USER"],
        "password": os.environ["OFFICE_DB_PASSWORD"],
        "database": os.environ["OFFICE_DB_NAME"],
    }
    try:
        with pymysql.connect(**settings, host="127.0.0.1",
                             port=int(os.environ.get("OFFICE_DB_PORT", "3306")),
                             charset="utf8mb4", cursorclass=DictCursor,
                             connect_timeout=5, read_timeout=12, write_timeout=12,
                             init_command="SET SESSION TRANSACTION ISOLATION LEVEL READ COMMITTED") as conn:
            try:
                yield MariaConnection(conn)
                conn.commit()
            except BaseException:
                conn.rollback()
                raise
    except (pymysql.OperationalError, pymysql.InterfaceError) as exc:
        raise OSError("Office database unavailable") from exc
