# skills/rhyme_finder.py
"""Rhyme finder skill for Portuguese lyric generation."""

# A mapping of rhyme endings to matching Portuguese words
RHYME_DATABASE = {
    "ao": [
        "coração", "canção", "solidão", "paixão", "ilusão", "razão", "violão",
        "perdão", "união", "estação", "imensidão", "decisão", "criação", "emoção"
    ],
    "ar": [
        "cantar", "amar", "olhar", "voar", "andar", "lembrar", "esperar",
        "chorar", "sonhar", "brilhar", "encontrar", "desvendar", "chegar", "falar"
    ],
    "er": [
        "viver", "querer", "saber", "ver", "perder", "escrever", "entender",
        "dizer", "trazer", "poder", "correr", "esconder", "amanhecer", "florescer"
    ],
    "ir": [
        "partir", "sorrir", "sentir", "seguir", "ouvir", "fugir", "abrir",
        "descobrir", "resistir", "surgir", "cair", "reunir", "construir", "pedir"
    ],
    "ade": [
        "saudade", "verdade", "cidade", "liberdade", "vontade", "amizade",
        "claridade", "realidade", "eternidade", "felicidade", "tempestade"
    ],
    "ente": [
        "mente", "sentente", "ausente", "presente", "gente", "diferente",
        "contente", "silente", "ardente", "corrente", "poente", "repente"
    ],
    "eza": [
        "tristeza", "beleza", "certeza", "natureza", "realeza", "nobreza",
        "leveza", "pureza", "fraqueza", "correnteza", "grandeza"
    ],
    "ura": [
        "procura", "ternura", "loucura", "doçura", "altura", "pintura",
        "costura", "criatura", "amargura", "aventura", "textura"
    ],
    "inha": [
        "caminha", "rainha", "linha", "minha", "sozinha", "andorinha",
        "noitinha", "estrelinha", "florzinha", "brisa"
    ],
    "oso": [
        "silencioso", "formoso", "saudoso", "amoroso", "misterioso",
        "grandioso", "luminoso", "doloroso", "ansioso", "precioso"
    ],
    "ido": [
        "perdido", "sentido", "ouvido", "vivido", "partido", "esquecido",
        "querido", "ferido", "florido", "aquecido", "adormecido"
    ],
    "ado": [
        "passado", "lado", "cansado", "olhado", "amado", "guardado",
        "desenhado", "silenciado", "iluminado", "acordado", "abandonado"
    ]
}

# Mapping suffixes to group keys
SUFFIX_TO_GROUP = {
    "ção": "ao", "são": "ao", "ão": "ao",
    "ar": "ar", "er": "er", "ir": "ir",
    "ade": "ade", "ente": "ente", "eza": "eza",
    "ura": "ura", "inha": "inha", "oso": "oso",
    "ido": "ido", "ado": "ado"
}


def find_rhymes(word: str, count: int = 8) -> dict:
    """Find words that rhyme with the given input word in Portuguese."""
    if not word:
        return {"word": "", "rhymes": [], "ending": ""}

    word = word.strip().lower()

    # Determine ending
    detected_ending = ""
    for suffix in sorted(SUFFIX_TO_GROUP.keys(), key=len, reverse=True):
        if word.endswith(suffix):
            detected_ending = SUFFIX_TO_GROUP[suffix]
            break

    # Default fallback if suffix is not recognized
    if not detected_ending:
        if len(word) >= 3:
            detected_ending = word[-2:]
        else:
            detected_ending = word

    # Retrieve rhymes
    rhymes = RHYME_DATABASE.get(detected_ending, [])

    # Filter out the input word itself
    rhymes = [r for r in rhymes if r != word]

    return {
        "word": word,
        "rhymes": rhymes[:count],
        "ending": detected_ending
    }


def suggest_line_ending(theme: str, current_line: str) -> dict:
    """Suggest rhyming line endings based on the theme and the current line.

    Args:
        theme: Song theme / mood
        current_line: The line that needs a rhyming partner
    """
    if not current_line:
        return {"current_ending_word": "", "suggestions": [], "theme": theme}

    # Extract last word
    words = [w.strip(".,!?;:") for w in current_line.split() if w.strip()]
    if not words:
        return {"current_ending_word": "", "suggestions": [], "theme": theme}

    last_word = words[-1].lower()
    rhyme_data = find_rhymes(last_word, count=6)

    # Make suggestions themed if possible (simulate sorting/filtering based on theme)
    suggestions = rhyme_data["rhymes"]

    return {
        "current_ending_word": last_word,
        "suggestions": suggestions,
        "theme": theme
    }
