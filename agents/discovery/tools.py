# agents/discovery/tools.py
"""Tools for the Discovery agent in MuseFlow."""

from skills.vibe_classifier import classify_vibe
from data.database import search_songs, get_all_songs
from security.audit import AuditLogger


def search_by_vibe(vibe_text: str, limit: int = 5) -> str:
    """Search for songs matching a specific emotion or vibe text.

    Args:
        vibe_text: Description of the vibe or feeling (e.g. 'uma música triste pra dias de chuva')
        limit: Max number of results (default 5)
    """
    vibe_data = classify_vibe(vibe_text)
    detected_vibes = vibe_data["detected_vibes"]

    # Search songs for each detected vibe
    all_results = []
    seen_ids = set()

    for vibe in detected_vibes:
        res = search_songs(vibe=vibe, limit=limit)
        for song in res:
            if song["id"] not in seen_ids:
                all_results.append(song)
                seen_ids.add(song["id"])

    # Log the search
    AuditLogger.log("listener", "SONG_SEARCHED", "query", vibe_text, {
        "detected_vibes": detected_vibes,
        "results_count": len(all_results)
    })

    if not all_results:
        return f"Não encontrei músicas no catálogo que combinem exatamente com a vibe `{vibe_text}`."

    # Format Markdown Table
    md = (
        f"### 🎵 Músicas recomendadas para a vibe: *\"{vibe_text}\"*\n"
        f"*(Vibes detectadas: {', '.join(detected_vibes)})*\n\n"
        f"| Título | Artista | Gênero | Tom | BPM | Acordes |\n"
        f"| :--- | :--- | :--- | :--- | :--- | :--- |\n"
    )
    for song in all_results[:limit]:
        md += f"| **{song['title']}** | {song['artist']} | {song['genre']} | `{song['key']}` | {song['tempo_bpm']} | `{song['chord_progression']}` |\n"

    return md


def search_by_genre(genre: str, limit: int = 5) -> str:
    """Search for songs within a specific musical genre.

    Args:
        genre: Genre name (e.g. 'Bossa Nova', 'MPB', 'Rock')
        limit: Max number of results (default 5)
    """
    results = search_songs(genre=genre, limit=limit)

    if not results:
        return f"Nenhuma música encontrada para o gênero `{genre}` no catálogo."

    md = (
        f"### 🎷 Músicas do Gênero: *{genre}*\n\n"
        f"| Título | Artista | Tom | BPM | Vibe |\n"
        f"| :--- | :--- | :--- | :--- | :--- |\n"
    )
    for song in results:
        vibes_str = ", ".join(song["vibe"])
        md += f"| **{song['title']}** | {song['artist']} | `{song['key']}` | {song['tempo_bpm']} | *{vibes_str}* |\n"

    return md


def get_song_details(title: str) -> str:
    """Get full details of a specific song in the database, including chord progression.

    Args:
        title: Title of the song
    """
    all_songs = get_all_songs()
    song = None
    title_lower = title.lower().strip()

    for s in all_songs:
        if s["title"].lower().strip() == title_lower or title_lower in s["title"].lower():
            song = s
            break

    if not song:
        return f"Não encontrei a música `{title}` no catálogo."

    vibes_str = ", ".join(song["vibe"])
    instruments_str = ", ".join(song["instruments"])

    md = (
        f"### 🎶 Detalhes da Música: **{song['title']}**\n\n"
        f"- **Artista:** {song['artist']}\n"
        f"- **Gênero:** {song['genre']}\n"
        f"- **Ano de Lançamento:** {song['year']}\n"
        f"- **Origem:** {'Nacional 🇧🇷' if song['origin'] == 'BR' else 'Internacional 🌎'}\n"
        f"- **Tom:** `{song['key']}`\n"
        f"- **Tempo (BPM):** {song['tempo_bpm']}\n"
        f"- **Vibe/Clima:** *{vibes_str}*\n"
        f"- **Instrumentos sugeridos:** {instruments_str}\n\n"
        f"#### 🎹 Harmonia e Cifras:\n"
        f"- **Progressão de acordes:** `{song['chord_progression']}`\n"
        f"- **Trecho marcante:** *\"{song['lyrics_snippet']}...\"*\n"
    )
    return md


def create_playlist(theme: str, count: int = 5) -> str:
    """Create a themed playlist using search and vibe categorization.

    Args:
        theme: Theme or name of the playlist (e.g. 'Fim de tarde na praia', 'Foco nos estudos')
        count: Number of songs to include (default 5)
    """
    vibe_data = classify_vibe(theme)
    genres = vibe_data["suggested_genres"]
    detected_vibes = vibe_data["detected_vibes"]

    all_songs = get_all_songs()
    playlist = []

    # Simple scoring matching
    for song in all_songs:
        score = 0
        # Check genre match
        if song["genre"] in genres:
            score += 3
        # Check vibe overlap
        overlap = set(song["vibe"]) & set(detected_vibes)
        score += len(overlap) * 2

        if score > 0:
            playlist.append((song, score))

    # Sort by score
    playlist.sort(key=lambda x: x[1], reverse=True)

    if not playlist:
        # Fallback to random 5 songs
        playlist = [(s, 0) for s in all_songs[:count]]

    md = (
        f"### 🎧 Playlist Temática: **{theme}**\n"
        f"*(Vibe sugerida: {', '.join(detected_vibes[:2])} / Ritmo: {vibe_data['suggested_tempo_range'][0]}-{vibe_data['suggested_tempo_range'][1]} BPM)*\n\n"
    )
    for idx, (song, _) in enumerate(playlist[:count], 1):
        md += f"{idx}. **{song['title']}** - {song['artist']} *({song['genre']})* — Tom: `{song['key']}` | BPM: {song['tempo_bpm']}\n"

    return md
