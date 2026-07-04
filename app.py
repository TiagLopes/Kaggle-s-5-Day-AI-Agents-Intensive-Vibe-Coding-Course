# app.py
"""FastAPI Web Service for MuseFlow."""

import os
import asyncio
import json
import uuid
from datetime import datetime
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Depends, Header
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel

from config import Config
from data.database import init_db, seed_db, get_db
from security.audit import AuditLogger
from security.pii_scrubber import PIIScrubber
from security.guardrails import InputGuardrail, OutputGuardrail
from agents.orchestrator.agent import orchestrator_agent
from google.adk.sessions import InMemorySessionService
from google.adk.runners import Runner
from google.genai import types

# Setup static files path
STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")

# ADK Session Service
session_service = InMemorySessionService()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager to handle startup/shutdown tasks."""
    print("Initializing MuseFlow Database...")
    init_db()
    seed_db()
    print("Database seeded and ready.")
    yield


app = FastAPI(
    title="MuseFlow API",
    description="Multi-Agent Music Composition and Discovery Platform",
    version="1.0.0",
    lifespan=lifespan
)

# Mount static files
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class ChatRequest(BaseModel):
    message: str
    user_id: str = "default_user"
    api_key: str = "demo-composer-key"


async def get_user_from_key(api_key: str = Header(...)) -> dict:
    """Dependency to validate API key."""
    if api_key not in Config.DEMO_API_KEYS:
        AuditLogger.log_security_event("AUTH_FAILED", {"api_key": api_key})
        raise HTTPException(status_code=401, detail="Chave de API inválida.")
    return Config.DEMO_API_KEYS[api_key]


async def run_agent_stream(user_message: str, user_id: str, websocket: WebSocket):
    """Run the ADK orchestrator agent and stream events back over WebSocket."""
    runner = Runner(
        agent=orchestrator_agent,
        app_name=Config.APP_NAME,
        session_service=session_service,
    )

    # Resolve or create session
    session = await session_service.create_session(
        app_name=Config.APP_NAME,
        user_id=user_id,
    )

    content = types.Content(
        role="user",
        parts=[types.Part(text=user_message)]
    )

    try:
        # Stream from ADK runner
        async for event in runner.run_async(
            user_id=user_id,
            session_id=session.id,
            new_message=content,
        ):
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if part.text:
                        # Send chunk to websocket
                        await websocket.send_json({
                            "type": "content",
                            "text": part.text
                        })
    except Exception as e:
        AuditLogger.log_security_event("AGENT_EXECUTION_ERROR", {
            "user_id": user_id,
            "error": str(e)
        })
        await websocket.send_json({
            "type": "error",
            "text": f"Ocorreu um erro durante a execução: {str(e)}"
        })


@app.get("/", response_class=HTMLResponse)
async def get_index():
    """Serve the single-page chat interface."""
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


@app.post("/api/chat")
async def rest_chat(request: ChatRequest):
    """REST endpoint for single-turn chat interaction."""
    # Auth validation
    if request.api_key not in Config.DEMO_API_KEYS:
        raise HTTPException(status_code=401, detail="Chave de API inválida.")

    user_info = Config.DEMO_API_KEYS[request.api_key]

    # Validate input length
    is_valid, err = InputGuardrail.validate_text_length(request.message, Config.MAX_INPUT_LENGTH)
    if not is_valid:
        raise HTTPException(status_code=400, detail=err)

    # Log incoming request
    AuditLogger.log(
        user_id=user_info["user_id"],
        action="CHAT_MESSAGE",
        entity_type="input",
        entity_id="api",
        details={"message_len": len(request.message)}
    )

    runner = Runner(
        agent=orchestrator_agent,
        app_name=Config.APP_NAME,
        session_service=session_service,
    )

    session = await session_service.create_session(
        app_name=Config.APP_NAME,
        user_id=user_info["user_id"],
    )

    content = types.Content(
        role="user",
        parts=[types.Part(text=request.message)]
    )

    response_text = ""
    try:
        async for event in runner.run_async(
            user_id=user_info["user_id"],
            session_id=session.id,
            new_message=content,
        ):
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if part.text:
                        response_text += part.text
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    # Validate output
    is_clean, violations = OutputGuardrail.validate_lyrics(response_text)
    if not is_clean:
        response_text = "Conteúdo bloqueado pelos guardrails de segurança."

    return {
        "response": response_text,
        "timestamp": datetime.now().isoformat()
    }


@app.websocket("/ws/chat")
async def websocket_chat(websocket: WebSocket):
    """Stateful WebSocket endpoint for real-time streaming chat."""
    await websocket.accept()

    try:
        # Expect first message to be credentials/api_key
        init_data = await websocket.receive_text()
        credentials = json.loads(init_data)
        api_key = credentials.get("api_key")

        if api_key not in Config.DEMO_API_KEYS:
            await websocket.send_json({"type": "error", "text": "Chave de API inválida."})
            await websocket.close(code=4001)
            return

        user_info = Config.DEMO_API_KEYS[api_key]
        user_id = user_info["user_id"]

        # Confirm connection
        await websocket.send_json({
            "type": "system",
            "text": f"Conectado como {user_info['name']} ({user_info['role']})"
        })

        # Main communication loop
        while True:
            data = await websocket.receive_text()
            message_data = json.loads(data)
            user_message = message_data.get("message", "").strip()

            if not user_message:
                continue

            # Input guardrails
            is_valid, err = InputGuardrail.validate_text_length(user_message, Config.MAX_INPUT_LENGTH)
            if not is_valid:
                await websocket.send_json({"type": "error", "text": err})
                continue

            # Log message
            AuditLogger.log(
                user_id=user_id,
                action="CHAT_MESSAGE",
                entity_type="websocket",
                entity_id="session",
                details={"message": user_message}
            )

            # Send typing status
            await websocket.send_json({"type": "typing", "active": True})

            try:
                # Stream the agent response
                await run_agent_stream(user_message, user_id, websocket)
            except Exception as e:
                await websocket.send_json({"type": "error", "text": f"Erro interno: {str(e)}"})
            finally:
                # Ensure typing indicator is always deactivated
                await websocket.send_json({"type": "typing", "active": False})

    except WebSocketDisconnect:
        print("WebSocket client disconnected.")
    except Exception as e:
        print(f"WebSocket exception: {str(e)}")


@app.get("/api/health")
async def health_check():
    """Service health status."""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "database": "connected"
    }


@app.get("/api/audit")
async def get_audit(user_info: dict = Depends(get_user_from_key)):
    """Admin-only endpoint to view structured audit log logs."""
    if user_info["role"] != "admin":
        raise HTTPException(status_code=403, detail="Acesso restrito a administradores.")
    return AuditLogger.get_recent(100)


if __name__ == "__main__":
    import uvicorn
    # Use config server port
    uvicorn.run("app:app", host=Config.HOST, port=Config.PORT, reload=True)
