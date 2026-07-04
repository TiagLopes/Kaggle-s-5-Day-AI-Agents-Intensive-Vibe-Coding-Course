# data/models.py
"""Pydantic models for MuseFlow data entities."""

from datetime import datetime
from pydantic import BaseModel, Field


class Song(BaseModel):
    """Model representing a song in the music catalog."""

    id: str
    title: str
    artist: str
    genre: str
    key: str
    tempo_bpm: int
    vibe: list[str] = Field(default_factory=list)
    instruments: list[str] = Field(default_factory=list)
    lyrics_snippet: str
    chord_progression: str
    year: int
    origin: str  # 'BR' or 'INTL'
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())


class Composition(BaseModel):
    """Model representing a generated user composition."""

    id: str
    title: str
    genre: str
    key: str
    tempo_bpm: int
    vibe: str
    lyrics: str
    chord_progression: str
    bass_line: str
    instrument: str
    created_by: str
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())


class ChordProgression(BaseModel):
    """Model representing a common chord progression structure."""

    name: str
    chords: list[str]
    genre_hint: list[str] = Field(default_factory=list)
    mood: list[str] = Field(default_factory=list)
    description_pt: str


class AuditEntry(BaseModel):
    """Model representing a structured security or operational audit log entry."""

    id: str
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())
    user_id: str
    action: str
    details: dict = Field(default_factory=dict)
