# agents/songwriter/tools.py
"""Tools for the Songwriter agent in MuseFlow."""

import uuid
from datetime import datetime
from skills.chord_generator import generate_chord_progression, generate_bass_line
from skills.rhyme_finder import find_rhymes
from data.database import add_composition
from security.audit import AuditLogger


def compose_lyrics(theme: str, genre: str, key: str = "C", mode: str = "Maior", instrument: str = "guitarra") -> str:
    """Compose the core musical structure, chord progression, and lyric sheet template.

    Args:
        theme: Theme or topic of the lyrics (e.g. 'cidade à noite', 'amor proibido')
        genre: Musical genre (e.g. 'MPB', 'Rock', 'Bossa Nova')
        key: Musical key (default 'C')
        mode: Key mode ('Maior' or 'Menor')
        instrument: Preferred instrument for chords representation ('guitarra', 'teclado', 'baixo')
    """
    # Map genre to a style
    genre_lower = genre.lower()
    style = "pop"
    if "bossa" in genre_lower:
        style = "bossa nova"
    elif "jazz" in genre_lower:
        style = "jazz"
    elif "blues" in genre_lower:
        style = "blues"
    elif "rock" in genre_lower:
        style = "rock"
    elif "sertanejo" in genre_lower:
        style = "sertanejo"

    # Generate chord progression and bass line
    chords_data = generate_chord_progression(key, mode, style)
    chords_list = chords_data["chords"]
    bass_data = generate_bass_line(chords_list, style)

    # Format chords and bass representation
    chords_str = " - ".join(chords_list)
    bass_notes_str = " - ".join(bass_data["bass_notes"])

    # Create composition ID and skeleton
    comp_id = f"comp-{uuid.uuid4().hex[:8]}"

    # Default lyric template (structure)
    lyrics_template = (
        f"[Verso 1]\n"
        f"(Base: {chords_list[0]} | Baixo: {bass_data['bass_notes'][0]})\n"
        f"Escreva o primeiro verso sobre: {theme}...\n\n"
        f"[Refrão]\n"
        f"(Base: {chords_str} | Baixo: {bass_notes_str})\n"
        f"Escreva um refrão marcante e emocionante...\n"
    )

    # Save to database
    comp_dict = {
        "id": comp_id,
        "title": f"Nova Composição sobre {theme}",
        "genre": genre,
        "key": f"{key} {mode}",
        "tempo_bpm": 100,
        "vibe": theme,
        "lyrics": lyrics_template,
        "chord_progression": chords_str,
        "bass_line": bass_notes_str,
        "instrument": instrument,
        "created_by": "composer",
        "created_at": datetime.now().isoformat()
    }

    try:
        add_composition(comp_dict)
        AuditLogger.log("composer", "COMPOSITION_CREATED", "composition", comp_id, {
            "theme": theme,
            "genre": genre,
            "key": f"{key} {mode}"
        })
    except Exception as e:
        AuditLogger.log_security_event("DATABASE_WRITE_ERROR", {"error": str(e)})

    # Format Markdown output for user/LLM
    result = (
        f"### 🎵 Estrutura Musical Gerada (ID: {comp_id})\n\n"
        f"**Tema:** {theme}\n"
        f"**Gênero:** {genre}\n"
        f"**Tom:** {key} {mode}\n"
        f"**Estilo de Acompanhamento:** {chords_data['progression_name']}\n\n"
        f"#### 🎹 Acordes Recomendados (para {instrument}):\n"
        f"| Instrumento | Progressão de Acordes |\n"
        f"| :--- | :--- |\n"
        f"| **{instrument.capitalize()}** | `{chords_str}` |\n\n"
        f"#### 🎸 Linha de Baixo ({instrument}):\n"
        f"- **Notas fundamentais:** `{bass_notes_str}`\n"
        f"- **Padrão rítmico:** {bass_data['pattern']}\n\n"
        f"#### 📝 Modelo de Letra (Template):\n"
        f"```text\n{lyrics_template}```\n\n"
        f"**Dica:** Utilize as rimas e o ritmo do baixo para dar andamento à canção!"
    )

    return result


def get_chord_suggestions(key: str, mode: str = "Maior", style: str = "Pop") -> str:
    """Get chord progression suggestions formatted as a Markdown table.

    Args:
        key: Musical key (e.g. 'C', 'G')
        mode: Key mode ('Maior' or 'Menor')
        style: Style hint ('Pop', 'Jazz', 'Bossa Nova', etc.)
    """
    data = generate_chord_progression(key, mode, style)
    chords_str = " - ".join(data["chords"])
    bass_data = generate_bass_line(data["chords"], style)
    bass_str = " - ".join(bass_data["bass_notes"])

    md = (
        f"### 🎼 Sugestão de Progressão Harmônica: {data['progression_name']}\n\n"
        f"- **Tom:** {key} {mode}\n"
        f"- **Estilo:** {style.capitalize()}\n"
        f"- **Descrição:** {data['description_pt']}\n\n"
        f"| Instrumento | Notas / Cifras | Detalhes |\n"
        f"| :--- | :--- | :--- |\n"
        f"| **Guitarra / Violão** | `{chords_str}` | Tocar em batida cheia |\n"
        f"| **Teclado** | `{chords_str}` | Acordes abertos na mão direita |\n"
        f"| **Baixo** | `{bass_str}` | {bass_data['pattern']} |\n"
    )
    return md


def find_rhyming_words(word: str) -> str:
    """Find rhyming words for a specific Portuguese word.

    Args:
        word: Word to find rhymes for
    """
    data = find_rhymes(word)
    if not data["rhymes"]:
        return f"Não encontrei rimas exatas no banco local para a palavra `{word}`."

    rhymes_str = ", ".join(data["rhymes"])
    return f"#### 📝 Rimas encontradas para `{word}` (sufixo: -{data['ending']}):\n- {rhymes_str}"
