# skills/chord_generator.py
"""Chord generation and transposing skill for MuseFlow."""

# The 12 keys
KEYS_MAJ = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
KEYS_MIN = ["Am", "A#m", "Bm", "Cm", "C#m", "Dm", "D#m", "Em", "Fm", "F#m", "Gm", "G#m"]

# Chord intervals relative to Major root note (semitones)
# Degree names: I, ii, iii, IV, V, vi, vii° (for major keys)
MAJOR_DEGREES = {
    "I": (0, ""),
    "ii": (2, "m"),
    "iii": (4, "m"),
    "IV": (5, ""),
    "V": (7, ""),
    "vi": (9, "m"),
    "vii°": (11, "dim"),
    "III": (4, ""),      # Custom/bossa modifiers
    "iv": (5, "m"),
    "bVII": (10, "")
}

# Degree names: i, ii°, III, iv, v, VI, VII (for minor keys)
MINOR_DEGREES = {
    "i": (0, "m"),
    "ii°": (2, "dim"),
    "III": (3, ""),
    "iv": (5, "m"),
    "v": (7, "m"),
    "VI": (8, ""),
    "VII": (10, "")
}


def transpose_degree(root_key: str, degree: str, is_minor: bool = False) -> str:
    """Transpose a Roman numeral degree into a chord in the given key."""
    # Normalize key (e.g. remove minor indicator if present in key like Am -> A)
    normalized_key = root_key.replace("m", "")
    if normalized_key not in KEYS_MAJ:
        return root_key  # Fallback

    root_idx = KEYS_MAJ.index(normalized_key)
    degree_map = MINOR_DEGREES if is_minor else MAJOR_DEGREES

    if degree not in degree_map:
        return degree  # Fallback

    semitones, suffix = degree_map[degree]
    target_idx = (root_idx + semitones) % 12
    target_note = KEYS_MAJ[target_idx]

    return f"{target_note}{suffix}"


def generate_chord_progression(key: str, mode: str = "Maior", style: str = "Pop") -> dict:
    """Generate chord progression suitable for the given key, mode, and style.

    Args:
        key: Musical key (e.g., 'C', 'G', 'A')
        mode: Key mode ('Maior' or 'Menor')
        style: Musical style ('Pop', 'Jazz', 'Bossa Nova', 'Blues', 'Rock', 'Sertanejo')
    """
    is_minor = mode.lower() == "menor"

    # Map styles to common roman numeral progressions
    style_progressions = {
        "pop": ["I", "V", "vi", "IV"] if not is_minor else ["i", "VI", "III", "VII"],
        "jazz": ["ii", "V", "I"] if not is_minor else ["ii°", "v", "i"],
        "bossa nova": ["I", "III", "IV", "iv"],
        "blues": ["I", "IV", "I", "V", "IV", "I"],
        "rock": ["I", "bVII", "IV", "I"],
        "sertanejo": ["I", "V", "vi", "IV"]
    }

    style_name_pt = {
        "pop": "Pop Moderno",
        "jazz": "Jazz Standard",
        "bossa nova": "Bossa Nova Clássica",
        "blues": "12-Bar Blues",
        "rock": "Classic Rock Progression",
        "sertanejo": "Sertanejo Universitário"
    }

    style_key = style.lower()
    if style_key not in style_progressions:
        style_key = "pop"

    degrees = style_progressions[style_key]
    chords = [transpose_degree(key, deg, is_minor) for deg in degrees]

    description_pt = f"Uma progressão de estilo {style_name_pt[style_key]} no tom de {key} {mode}."

    return {
        "key": key,
        "mode": mode,
        "style": style_key,
        "chords": chords,
        "progression_name": style_name_pt[style_key],
        "description_pt": description_pt
    }


def generate_bass_line(chord_progression: list[str], style: str = "Pop") -> dict:
    """Generate a simple bass line pattern given a chord progression.

    Args:
        chord_progression: List of chords (e.g., ['C', 'G', 'Am', 'F'])
        style: Musical style
    """
    bass_notes = []
    for chord in chord_progression:
        # Extract root note (e.g. Cmaj7 -> C, F#m -> F#)
        root = chord
        for suffix in ["maj7", "min7", "dim", "maj", "min", "7", "m"]:
            if chord.endswith(suffix):
                root = chord[:-len(suffix)]
                break
        bass_notes.append(root)

    # Style-specific patterns
    style_key = style.lower()
    if style_key == "jazz":
        pattern = "Walking bass: Fundamentais e quintas alternando em semínimas (4/4)"
        desc = "Uma linha de baixo típica de Jazz, com movimento fluido."
    elif style_key == "bossa nova":
        pattern = "Padrão sincopado: Tônica no tempo 1, Quinta no contratempo do 2"
        desc = "Marcação característica da bossa, elegante e precisa."
    elif style_key == "rock":
        pattern = "Colcheias retas na fundamental do acorde (8 batidas por compasso)"
        desc = "Uma linha reta e enérgica ideal para manter o groove rock."
    else:
        pattern = "Fundamental sustentada (Semibreve em 4/4)"
        desc = "Uma base simples focando na fundamental de cada acorde."

    return {
        "chords": chord_progression,
        "bass_notes": bass_notes,
        "pattern": pattern,
        "description_pt": desc
    }
