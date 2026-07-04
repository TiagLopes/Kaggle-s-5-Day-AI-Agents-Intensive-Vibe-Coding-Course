# agents/orchestrator/app_agent.py
"""ADK 2.0 main App entrypoint for MuseFlow."""

import os
from google.adk.apps import App
from agents.orchestrator.agent import orchestrator_agent
from security.callbacks import SecurityCallbacks

# Ensure correct genai setup
os.environ.setdefault("GOOGLE_GENAI_USE_VERTEXAI", "False")

# Instantiate security callbacks
security = SecurityCallbacks()

# Create the main ADK application
app = App(
    root_agent=orchestrator_agent,
    name="museflow"
)
