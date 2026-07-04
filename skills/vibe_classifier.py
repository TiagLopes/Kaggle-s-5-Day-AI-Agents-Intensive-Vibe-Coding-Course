# skills/vibe_classifier.py
"""Music vibe and mood classification skill for MuseFlow."""

from config import Config

# Detailed configuration mapping for each vibe
VIBE_CONFIG = {
    "melancolia": {
        "description_pt": "Sentimento de tristeza suave, saudade profunda ou quietude pensativa.",
        "tempo_range": (60, 85),
        "mode": "Menor",
        "genres": ["MPB", "Blues", "Lo-fi", "R&B"],
        "instruments": ["teclado", "baixo", "guitarra"]
    },
    "energia": {
        "description_pt": "Ritmo acelerado, forte marcação e dinamismo elevado.",
        "tempo_range": (120, 150),
        "mode": "Maior",
        "genres": ["Rock", "Rock Nacional", "Funk", "Pop"],
        "instruments": ["guitarra", "baixo"]
    },
    "relaxar": {
        "description_pt": "Clima leve, calmo e tranquilo ideal para descansar ou desestressar.",
        "tempo_range": (70, 95),
        "mode": "Maior",
        "genres": ["Bossa Nova", "Reggae", "Lo-fi", "Jazz"],
        "instruments": ["guitarra", "teclado", "baixo"]
    },
    "alegria": {
        "description_pt": "Vibe alto astral, ritmos dançantes e melodias brilhantes.",
        "tempo_range": (110, 135),
        "mode": "Maior",
        "genres": ["Samba", "Pop", "Forró", "Pagode"],
        "instruments": ["guitarra", "baixo"]
    },
    "romantismo": {
        "description_pt": "Melodias emotivas, andamento lento a médio e harmonia rica.",
        "tempo_range": (70, 90),
        "mode": "Maior",
        "genres": ["Bossa Nova", "Sertanejo", "Soul", "R&B"],
        "instruments": ["teclado", "guitarra", "baixo"]
    },
    "nostalgia": {
        "description_pt": "Sentimento de saudade de tempos passados, com sonoridade retrô ou acústica.",
        "tempo_range": (80, 105),
        "mode": "Menor",
        "genres": ["MPB", "Rock Nacional", "Country", "Blues"],
        "instruments": ["guitarra", "baixo"]
    },
    "raiva": {
        "description_pt": "Sonoridade agressiva, guitarras distorcidas ou batidas pesadas.",
        "tempo_range": (130, 160),
        "mode": "Menor",
        "genres": ["Rock", "Rock Nacional", "Blues"],
        "instruments": ["guitarra", "baixo"]
    },
    "paz": {
        "description_pt": "Harmonias serenas, espaçamento e andamento relaxado.",
        "tempo_range": (60, 80),
        "mode": "Maior",
        "genres": ["Bossa Nova", "Reggae", "Lo-fi"],
        "instruments": ["teclado", "guitarra"]
    },
    "festa": {
        "description_pt": "Andamento rápido, propício para dançar, cantar junto e comemorações.",
        "tempo_range": (120, 145),
        "mode": "Maior",
        "genres": ["Funk", "Samba", "Pagode", "Pop"],
        "instruments": ["baixo", "teclado"]
    },
    "introspecção": {
        "description_pt": "Foco interior, harmonias misteriosas ou minimalistas.",
        "tempo_range": (55, 80),
        "mode": "Menor",
        "genres": ["MPB", "Jazz", "Lo-fi"],
        "instruments": ["teclado", "baixo"]
    },
    "motivação": {
        "description_pt": "Batida encorajadora, crescendo musical e letras inspiradoras.",
        "tempo_range": (100, 125),
        "mode": "Maior",
        "genres": ["Rock", "Pop", "Soul"],
        "instruments": ["guitarra", "baixo", "teclado"]
    },
    "esperança": {
        "description_pt": "Melodias doces e crescentes que transmitem positividade e futuro.",
        "tempo_range": (85, 110),
        "mode": "Maior",
        "genres": ["Pop", "Reggae", "MPB"],
        "instruments": ["guitarra", "teclado", "baixo"]
    }
}

# Keyword map to trigger vibes
KEYWORD_MAP = {
    "triste": "melancolia", "melancol": "melancolia", "sofrer": "melancolia", "choro": "melancolia", "dor": "melancolia",
    "energia": "energia", "forte": "energia", "pesado": "energia", "rápido": "energia", "acelerado": "energia",
    "relaxar": "relaxar", "calmo": "relaxar", "suave": "relaxar", "tranquilo": "relaxar", "zen": "relaxar",
    "alegre": "alegria", "feliz": "alegria", "sorrir": "alegria", "divertido": "alegria",
    "amor": "romantismo", "romântico": "romantismo", "namorar": "romantismo", "paixão": "romantismo",
    "saudade": "nostalgia", "lembrar": "nostalgia", "antigo": "nostalgia", "retrô": "nostalgia", "passado": "nostalgia",
    "raiva": "raiva", "ódio": "raiva", "bravo": "raiva", "agressivo": "raiva",
    "paz": "paz", "sereno": "paz", "leve": "paz",
    "festa": "festa", "dançar": "festa", "balada": "festa", "comemorar": "festa",
    "pensativo": "introspecção", "interior": "introspecção", "calado": "introspecção", "sozinho": "introspecção",
    "motiva": "motivação", "força": "motivação", "foco": "motivação", "superar": "motivação",
    "esperança": "esperança", "futuro": "esperança", "acreditar": "esperança"
}


def classify_vibe(text: str) -> dict:
    """Classify input text to extract vibes and return musical suggestions."""
    if not text:
        return {
            "detected_vibes": ["paz"],
            "suggested_tempo_range": (80, 100),
            "suggested_mode": "Maior",
            "suggested_genres": ["MPB"],
            "confidence": 0.5
        }

    lower_text = text.lower()
    vibe_counts = {}

    for keyword, vibe in KEYWORD_MAP.items():
        if keyword in lower_text:
            vibe_counts[vibe] = vibe_counts.get(vibe, 0) + 1

    # Extract vibes
    if vibe_counts:
        sorted_vibes = sorted(vibe_counts.items(), key=lambda x: x[1], reverse=True)
        detected_vibes = [v[0] for v in sorted_vibes]
        confidence = min(0.95, 0.5 + (0.15 * len(vibe_counts)))
    else:
        # Default fallback
        detected_vibes = ["paz"]
        confidence = 0.3

    primary_vibe = detected_vibes[0]
    config = VIBE_CONFIG[primary_vibe]

    return {
        "detected_vibes": detected_vibes,
        "suggested_tempo_range": config["tempo_range"],
        "suggested_mode": config["mode"],
        "suggested_genres": config["genres"],
        "confidence": confidence
    }


def get_vibe_description(vibe: str) -> dict:
    """Get the full musical parameters dictionary for a vibe."""
    vibe_key = vibe.lower().strip()
    if vibe_key not in VIBE_CONFIG:
        vibe_key = "paz"

    config = VIBE_CONFIG[vibe_key]
    return {
        "vibe": vibe_key,
        "description_pt": config["description_pt"],
        "tempo_range": config["tempo_range"],
        "mode": config["mode"],
        "genres": config["genres"],
        "instruments": config["instruments"]
    }
