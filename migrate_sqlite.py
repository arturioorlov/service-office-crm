"""Import a stopped office SQLite snapshot into MariaDB, checking every retained field."""

import argparse
import sqlite3
from pathlib import Path

from database import db, sqlite_fixture


LEAD_COLUMNS = ("id", "ref", "created_at", "updated_at", "language", "service", "name", "phone",
                "area", "message", "email", "status", "note", "revision")


def reconcile(source, target, table, columns, key):
    select_columns = ", ".join(columns)
    # Older office releases did not have the edit revision column.
    fields = {row["name"] for row in source.execute(f"PRAGMA table_info({table})")}
    expressions = []
    for name in columns:
        if name == "revision" and name not in fields:
            expressions.append("1 AS revision")
        else:
            expressions.append(name)
    original = [dict(row) for row in source.execute(f"SELECT {', '.join(expressions)} FROM {table} ORDER BY {key}")]
    marks = ", ".join("?" for _ in columns)
    for row in original:
        present = target.execute(f"SELECT {select_columns} FROM {table} WHERE {key}=?", (row[key],)).fetchone()
        if present is None:
            target.execute(f"INSERT INTO {table} ({select_columns}) VALUES ({marks})", tuple(row[c] for c in columns))
        elif present != row:
            raise RuntimeError(f"Source and destination differ in {table}. Transaction rolled back.")
    restored = list(target.execute(f"SELECT {select_columns} FROM {table} ORDER BY {key}"))
    if restored != original:
        raise RuntimeError(f"Reconciliation failed for {table}. Transaction rolled back.")
    return len(restored)


def run(snapshot):
    if sqlite_fixture() is not None:
        raise RuntimeError("Unset OFFICE_DB for the MariaDB migration")
    snapshot = snapshot.resolve(strict=True)
    wal = Path(str(snapshot) + "-wal")
    if wal.exists() and wal.stat().st_size:
        raise RuntimeError("Use a standalone SQLite backup with all WAL changes included")
    source = sqlite3.connect(snapshot.as_uri() + "?mode=ro&immutable=1", uri=True)
    source.row_factory = sqlite3.Row
    try:
        source.execute("BEGIN")
        if source.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise RuntimeError("Source snapshot failed its integrity check")
        with db() as target:
            count = reconcile(source, target, "leads", LEAD_COLUMNS, "id")
    finally:
        source.close()
    print(f"Leads: reconciled {count} rows")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    run(parser.parse_args().snapshot)
