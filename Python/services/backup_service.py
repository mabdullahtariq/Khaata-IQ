"""
Database backup/restore service.

Uses sqlite3.Connection.backup() rather than a plain file copy. The
app's database runs in WAL mode (see database.py), where recently
committed data can live in a separate -wal file rather than the main
.db file - a naive `shutil.copy()` of just the .db file could produce
a backup missing recent transactions. backup() consolidates
everything into one consistent file regardless of WAL state.
"""

import sqlite3
from datetime import datetime
from pathlib import Path

from config import DATABASE_PATH, BASE_DIR

BACKUP_DIR = BASE_DIR / "backups"


def backup_database():
    """
    Writes a complete, consistent snapshot of the current database to
    backups/retailiq_backup_<timestamp>.db and returns its path.
    """

    BACKUP_DIR.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    dest_path = BACKUP_DIR / f"retailiq_backup_{timestamp}.db"

    source_conn = sqlite3.connect(DATABASE_PATH)

    try:
        dest_conn = sqlite3.connect(dest_path)

        try:
            source_conn.backup(dest_conn)
        finally:
            dest_conn.close()

    finally:
        source_conn.close()

    return dest_path


def restore_database(backup_path):
    """
    Overwrites the live database with the contents of backup_path.

    The app should be restarted immediately after this - other parts
    of the app may already hold open connections/cached state pointed
    at the database as it was before the restore.
    """

    backup_path = Path(backup_path)

    if not backup_path.exists():
        raise FileNotFoundError(f"Backup file not found: {backup_path}")

    # Basic sanity check that this is actually a Khaata IQ database,
    # not an arbitrary file the user picked by mistake.
    source_conn = sqlite3.connect(backup_path)

    try:
        try:
            tables = {
                row[0]
                for row in source_conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                )
            }
        except sqlite3.DatabaseError:
            raise ValueError(
                "This doesn't look like a Khaata IQ database backup."
            )

        required = {"products", "sales", "inventory_transactions"}

        if not required.issubset(tables):
            raise ValueError(
                "This doesn't look like a Khaata IQ database backup."
            )

        dest_conn = sqlite3.connect(DATABASE_PATH)

        try:
            source_conn.backup(dest_conn)
        finally:
            dest_conn.close()

    finally:
        source_conn.close()


def list_backups():
    """Returns available backup files, most recent first."""

    if not BACKUP_DIR.exists():
        return []

    return sorted(
        BACKUP_DIR.glob("retailiq_backup_*.db"),
        key=lambda p: p.stat().st_mtime,
        reverse=True
    )
