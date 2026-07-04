# tests/test_museflow.py
"""Unit tests for MuseFlow components."""

import os
import sys
import pytest

# Add project root to sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import Config
from data.database import init_db, seed_db, get_all_songs, search_songs
from skills.chord_generator import generate_chord_progression, transpose_degree
from skills.rhyme_finder import find_rhymes
from skills.vibe_classifier import classify_vibe
from security.pii_scrubber import PIIScrubber
from security.guardrails import InputGuardrail, OutputGuardrail


@pytest.fixture(scope="module", autouse=True)
def setup_test_db():
    """Setup a temporary database for testing."""
    original_db = Config.DB_PATH
    Config.DB_PATH = "data/test_museflow.db"
    
    # Initialize and seed
    init_db()
    seed_db()
    
    yield
    
    # Cleanup test db
    if os.path.exists(Config.DB_PATH):
        try:
            os.remove(Config.DB_PATH)
        except PermissionError:
            pass
    Config.DB_PATH = original_db


def test_database_seeding():
    """Ensure the database was successfully initialized and seeded with 30 songs."""
    songs = get_all_songs()
    assert len(songs) == 30
    
    # Verify we have both Brazilian and International songs
    br_songs = [s for s in songs if s["origin"] == "BR"]
    intl_songs = [s for s in songs if s["origin"] == "INTL"]
    
    assert len(br_songs) == 15
    assert len(intl_songs) == 15


def test_song_search():
    """Test searching songs by genre and vibe."""
    # Search by genre
    bossa_songs = search_songs(genre="Bossa Nova")
    assert len(bossa_songs) > 0
    assert bossa_songs[0]["artist"] in ["Tom Jobim", "Vinícius de Moraes"]

    # Search by vibe (contains nostalgia)
    nostalgic_songs = search_songs(vibe="nostalgia")
    assert len(nostalgic_songs) > 0


def test_chord_transposition():
    """Test chord transposer degree transposition logic."""
    # C Major scale: I=C, ii=Dm, V=G, vi=Am
    assert transpose_degree("C", "I", is_minor=False) == "C"
    assert transpose_degree("C", "ii", is_minor=False) == "Dm"
    assert transpose_degree("C", "V", is_minor=False) == "G"
    assert transpose_degree("C", "vi", is_minor=False) == "Am"

    # Transpose to G Major
    assert transpose_degree("G", "IV", is_minor=False) == "C"
    assert transpose_degree("G", "V", is_minor=False) == "D"


def test_chord_progression_generation():
    """Test chord progression styles mapping."""
    prog = generate_chord_progression("C", "Maior", "Pop")
    assert prog["chords"] == ["C", "G", "Am", "F"]

    prog_jazz = generate_chord_progression("C", "Maior", "Jazz")
    assert prog_jazz["chords"] == ["Dm", "G", "C"]


def test_rhyme_finder():
    """Test Portuguese rhyme finder phonetic lookup."""
    rhymes = find_rhymes("coração")
    assert "canção" in rhymes["rhymes"]
    assert "paixão" in rhymes["rhymes"]

    rhymes_ar = find_rhymes("cantar")
    assert "amar" in rhymes_ar["rhymes"]


def test_vibe_classifier():
    """Test classifier correctly detects moods."""
    res = classify_vibe("uma melodia triste e nostálgica")
    assert "melancolia" in res["detected_vibes"] or "nostalgia" in res["detected_vibes"]
    assert res["suggested_mode"] == "Menor"

    res_happy = classify_vibe("ritmo alegre e de festa")
    assert "alegria" in res_happy["detected_vibes"] or "festa" in res_happy["detected_vibes"]
    assert res_happy["suggested_mode"] == "Maior"


def test_pii_scrubber():
    """Test PII Scrubber correctly filters out sensitive tokens."""
    text_with_cpf = "Minha música escrita por Lucas com CPF 123.456.789-00"
    scrubbed, categories = PIIScrubber.scrub(text_with_cpf)
    assert "[CPF REMOVIDO]" in scrubbed
    assert "123.456.789-00" not in scrubbed
    assert "CPF" in categories

    text_with_email = "Contato do compositor: compositor@museflow.com"
    scrubbed_email, categories_email = PIIScrubber.scrub(text_with_email)
    assert "[EMAIL REMOVIDO]" in scrubbed_email
    assert "EMAIL" in categories_email


def test_guardrails():
    """Test guardrails blocking inappropriate input and long sequences."""
    # Length validation
    is_valid, err = InputGuardrail.validate_text_length("a" * 3000, max_length=2000)
    assert not is_valid
    assert "excede" in err

    # Slur validation
    is_clean, violations = InputGuardrail.check_inappropriate_content("Esta letra contem racismo imbecil")
    assert not is_clean
    assert "racismo" in violations
