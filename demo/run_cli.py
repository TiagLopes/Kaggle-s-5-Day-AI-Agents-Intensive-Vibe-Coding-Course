# demo/run_cli.py
"""Interactive CLI client for MuseFlow Command Center."""

import asyncio
import os
import sys

# Add project root to sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import Config

# Setup Vertex credentials mock
os.environ.setdefault("GOOGLE_GENAI_USE_VERTEXAI", "False")


async def main():
    from data.database import init_db, seed_db
    
    # Initialize and seed database
    print("🤖 MuseFlow: Inicializando Banco de Dados...")
    init_db()
    seed_db()

    print("\n" + "="*60)
    print("  🎵 MuseFlow Command Center — NovaTech Studio")
    print("  Multi-Agent Music Composition & Discovery Platform")
    print("="*60)
    print("\nAgentes Especialistas Ativos:")
    print("  ✍️ Compositor — Letras, cifras de acordes e rimas (Guitarra/Teclado/Baixo)")
    print("  🔎 Descoberta — Curadoria musical, playlists e detalhes do catálogo")
    print("  🎛️ Orquestrador — Roteamento inteligente de intenções")
    print("\nEscolha sua identidade de demonstração:")
    print("  1. Lucas Compositor (Composer Key)")
    print("  2. Maria Ouvinte (Listener Key)")
    print("  3. Admin Studio (Admin Key)")
    
    choice = input("\nSelecione (1-3) [padrão: 1]: ").strip()
    if choice == "2":
        api_key = "demo-listener-key"
    elif choice == "3":
        api_key = "demo-admin-key"
    else:
        api_key = "demo-composer-key"

    user_info = Config.DEMO_API_KEYS[api_key]
    user_id = user_info["user_id"]

    print(f"\n✅ Conectado como: {user_info['name']} ({user_info['role']})")
    print("Digite 'sair' para encerrar. Experimente frases como:")
    print("  - 'Compor um samba alegre em tom de D'")
    print("  - 'Quais os acordes de Garota de Ipanema?'")
    print("  - 'Playlist de 4 músicas relaxantes'")
    print("-" * 60)

    # Setup ADK Runner
    from google.adk.sessions import InMemorySessionService
    from google.adk.runners import Runner
    from google.genai import types
    from agents.orchestrator.agent import orchestrator_agent

    session_service = InMemorySessionService()
    runner = Runner(
        agent=orchestrator_agent,
        app_name=Config.APP_NAME,
        session_service=session_service,
    )
    
    session = await session_service.create_session(
        app_name=Config.APP_NAME,
        user_id=user_id,
    )

    while True:
        try:
            user_input = input(f"\n👤 {user_info['name']}: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n👋 Até logo!")
            break

        if user_input.lower() in ("sair", "exit", "quit"):
            print("\n👋 Até logo!")
            break
        if not user_input:
            continue

        content = types.Content(
            role="user",
            parts=[types.Part(text=user_input)]
        )

        print("\n🤖 MuseFlow: ", end="", flush=True)
        try:
            async for event in runner.run_async(
                user_id=user_id,
                session_id=session.id,
                new_message=content,
            ):
                if event.content and event.content.parts:
                    for part in event.content.parts:
                        if part.text:
                            print(part.text, end="", flush=True)
            print()
        except Exception as e:
            print(f"\n❌ Erro durante a geração: {str(e)}")


if __name__ == "__main__":
    # Ensure event loop runs cleanly on Windows
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(main())
