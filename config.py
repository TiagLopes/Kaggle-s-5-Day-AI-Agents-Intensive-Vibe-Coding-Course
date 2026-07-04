# config.py
"""Central configuration for MuseFlow."""

import os
from pathlib import Path


class Config:
    """Project-wide configuration constants."""

    # --- Paths ---
    PROJECT_ROOT: Path = Path(__file__).resolve().parent
    DATA_DIR: Path = PROJECT_ROOT / "data"
    DB_PATH: Path = DATA_DIR / "museflow.db"

    # --- LLM ---
    MODEL_NAME: str = os.getenv("MUSEFLOW_MODEL", "gemini-3.1-flash-lite")

    # --- Instruments ---
    INSTRUMENTS: list[str] = ["guitarra", "teclado", "baixo"]

    # --- Genres ---
    GENRES_BR: list[str] = [
        "MPB", "Bossa Nova", "Samba", "Rock Nacional",
        "Sertanejo", "Pagode", "Forró", "Funk",
    ]
    GENRES_INTL: list[str] = [
        "Pop", "Rock", "Jazz", "Blues", "R&B",
        "Soul", "Country", "Reggae", "Lo-fi",
    ]
    ALL_GENRES: list[str] = GENRES_BR + GENRES_INTL

    # --- Musical Keys ---
    KEYS: list[str] = [
        "C", "C#", "D", "D#", "E", "F",
        "F#", "G", "G#", "A", "A#", "B",
    ]
    MODES: list[str] = ["Maior", "Menor"]

    # --- Vibes / Moods ---
    VIBES: list[str] = [
        "nostalgia", "energia", "melancolia", "relaxar",
        "alegria", "romantismo", "raiva", "esperança",
        "festa", "introspecção", "motivação", "paz",
    ]

    # --- Security ---
    MAX_LYRIC_LENGTH: int = 5000
    MAX_INPUT_LENGTH: int = 2000
    AUDIT_LOG_PATH: Path = DATA_DIR / "audit.log"

    # --- Web Server ---
    HOST: str = os.getenv("MUSEFLOW_HOST", "127.0.0.1")
    PORT: int = int(os.getenv("MUSEFLOW_PORT", "8090"))
    APP_NAME: str = "museflow"

    # --- Demo API Keys ---
    DEMO_API_KEYS: dict[str, dict] = {
        "demo-composer-key": {
            "user_id": "composer",
            "name": "Lucas Compositor",
            "role": "composer",
        },
        "demo-listener-key": {
            "user_id": "listener",
            "name": "Maria Ouvinte",
            "role": "listener",
        },
        "demo-admin-key": {
            "user_id": "admin",
            "name": "Admin Studio",
            "role": "admin",
        },
    }
