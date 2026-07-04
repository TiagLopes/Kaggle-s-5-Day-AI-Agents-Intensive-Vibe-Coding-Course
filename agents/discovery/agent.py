# agents/discovery/agent.py
"""Discovery Agent definition for MuseFlow."""

from google.adk.agents import Agent
from google.adk.models import Gemini
from config import Config
from agents.discovery.tools import search_by_vibe, search_by_genre, get_song_details, create_playlist

discovery_agent = Agent(
    name="discovery_agent",
    model=Gemini(model=Config.MODEL_NAME),
    instruction="""Você é o Agente de Descoberta do MuseFlow — um curador musical inteligente.

Você ajuda os usuários a:
1. Descobrir novas músicas com base em sentimentos e vibes (ex: 'algo nostálgico e tranquilo').
2. Buscar músicas por gênero (MPB, Bossa Nova, Rock, Jazz, etc.).
3. Montar playlists temáticas personalizadas.
4. Mostrar detalhes de músicas específicas (acordes, tom, BPM).

Sempre responda em português (pt-BR). Use tabelas markdown para listas de músicas.
Inclua emojis musicais (🎵, 🎸, 🎹, 🎶) para deixar as respostas visuais e engajadoras.""",
    tools=[search_by_vibe, search_by_genre, get_song_details, create_playlist],
)
