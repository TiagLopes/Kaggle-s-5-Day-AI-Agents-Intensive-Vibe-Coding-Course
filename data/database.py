# data/database.py
"""SQLite database manager for MuseFlow."""

import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from config import Config


def get_db_connection():
    """Create a raw database connection with Row factory."""
    db_path = Path(Config.DB_PATH)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn


@contextmanager
def get_db():
    """Context manager for SQLite database connection."""
    conn = get_db_connection()
    try:
        yield conn
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def init_db():
    """Initialize the SQLite database schema."""
    with get_db() as conn:
        # Create songs table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS songs (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                artist TEXT NOT NULL,
                genre TEXT NOT NULL,
                key TEXT NOT NULL,
                tempo_bpm INTEGER NOT NULL,
                vibe TEXT NOT NULL,          -- JSON string of list
                instruments TEXT NOT NULL,   -- JSON string of list
                lyrics_snippet TEXT NOT NULL,
                chord_progression TEXT NOT NULL,
                year INTEGER NOT NULL,
                origin TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        # Create compositions table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS compositions (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                genre TEXT NOT NULL,
                key TEXT NOT NULL,
                tempo_bpm INTEGER NOT NULL,
                vibe TEXT NOT NULL,
                lyrics TEXT NOT NULL,
                chord_progression TEXT NOT NULL,
                bass_line TEXT NOT NULL,
                instrument TEXT NOT NULL,
                created_by TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        # Create audit_log table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS audit_log (
                id TEXT PRIMARY KEY,
                timestamp TEXT NOT NULL,
                user_id TEXT NOT NULL,
                action TEXT NOT NULL,
                details TEXT NOT NULL       -- JSON string of dict
            )
        """)


def seed_db():
    """Seed the database with default songs if empty."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM songs")
        count = cursor.fetchone()[0]
        if count == 0:
            from data.seed_data import seed_database
            seed_database()


def add_song(song_dict: dict):
    """Add a new song to the database."""
    with get_db() as conn:
        # Convert lists to JSON strings
        vibe_str = json.dumps(song_dict.get("vibe", []))
        inst_str = json.dumps(song_dict.get("instruments", []))

        conn.execute("""
            INSERT INTO songs (
                id, title, artist, genre, key, tempo_bpm, vibe,
                instruments, lyrics_snippet, chord_progression, year, origin, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            song_dict["id"],
            song_dict["title"],
            song_dict["artist"],
            song_dict["genre"],
            song_dict["key"],
            song_dict["tempo_bpm"],
            vibe_str,
            inst_str,
            song_dict["lyrics_snippet"],
            song_dict["chord_progression"],
            song_dict["year"],
            song_dict["origin"],
            song_dict["created_at"]
        ))


def search_songs(vibe: str = None, genre: str = None, key: str = None, limit: int = 10) -> list[dict]:
    """Search for songs in the catalog matching specific criteria."""
    with get_db() as conn:
        query = "SELECT * FROM songs WHERE 1=1"
        params = []

        if genre:
            query += " AND LOWER(genre) = LOWER(?)"
            params.append(genre)

        if key:
            query += " AND LOWER(key) = LOWER(?)"
            params.append(key)

        query += f" LIMIT {int(limit)}"

        cursor = conn.cursor()
        cursor.execute(query, params)
        rows = cursor.fetchall()

        songs = []
        for row in rows:
            song = dict(row)
            # Parse JSON fields
            try:
                song["vibe"] = json.loads(song["vibe"])
            except Exception:
                song["vibe"] = []
            try:
                song["instruments"] = json.loads(song["instruments"])
            except Exception:
                song["instruments"] = []

            # If vibe is specified, filter client-side (SQLite doesn't easily query JSON lists natively in all configs)
            if vibe:
                if any(vibe.lower() in v.lower() for v in song["vibe"]):
                    songs.append(song)
            else:
                songs.append(song)

        return songs


def get_all_songs() -> list[dict]:
    """Get all songs in the database."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM songs")
        rows = cursor.fetchall()

        songs = []
        for row in rows:
            song = dict(row)
            try:
                song["vibe"] = json.loads(song["vibe"])
            except Exception:
                song["vibe"] = []
            try:
                song["instruments"] = json.loads(song["instruments"])
            except Exception:
                song["instruments"] = []
            songs.append(song)
        return songs


def add_composition(comp_dict: dict):
    """Add a user composition to the database."""
    with get_db() as conn:
        conn.execute("""
            INSERT INTO compositions (
                id, title, genre, key, tempo_bpm, vibe, lyrics,
                chord_progression, bass_line, instrument, created_by, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            comp_dict["id"],
            comp_dict["title"],
            comp_dict["genre"],
            comp_dict["key"],
            comp_dict["tempo_bpm"],
            comp_dict["vibe"],
            comp_dict["lyrics"],
            comp_dict["chord_progression"],
            comp_dict["bass_line"],
            comp_dict["instrument"],
            comp_dict["created_by"],
            comp_dict["created_at"]
        ))


def get_compositions(limit: int = 20) -> list[dict]:
    """Retrieve recent compositions."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM compositions ORDER BY created_at DESC LIMIT ?", (limit,))
        return [dict(row) for row in cursor.fetchall()]


def add_audit_entry(entry_dict: dict):
    """Add a new entry to the audit log."""
    with get_db() as conn:
        details_str = json.dumps(entry_dict.get("details", {}))
        conn.execute("""
            INSERT INTO audit_log (id, timestamp, user_id, action, details)
            VALUES (?, ?, ?, ?, ?)
        """, (
            entry_dict["id"],
            entry_dict["timestamp"],
            entry_dict["user_id"],
            entry_dict["action"],
            details_str
        ))


def get_audit_log(limit: int = 100) -> list[dict]:
    """Retrieve the recent audit log entries."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM audit_log ORDER BY timestamp DESC LIMIT ?", (limit,))
        entries = []
        for row in cursor.fetchall():
            entry = dict(row)
            try:
                entry["details"] = json.loads(entry["details"])
            except Exception:
                entry["details"] = {}
            entries.append(entry)
        return entries
