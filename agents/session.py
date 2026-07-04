# agents/session.py
"""Session service provider for ADK 2.0."""

from google.adk.sessions import InMemorySessionService

_session_service = InMemorySessionService()


def get_session_service() -> InMemorySessionService:
    """Return the global in-memory session service instance."""
    return _session_service
