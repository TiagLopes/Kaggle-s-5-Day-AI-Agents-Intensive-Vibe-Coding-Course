# security/callbacks.py
"""ADK Callbacks for MuseFlow security enforcement."""

import logging
from google.adk.agents.callback_context import CallbackContext
from google.adk.models import LlmRequest, LlmResponse
from google.genai import types
from security.pii_scrubber import PIIScrubber
from security.audit import AuditLogger

# Injection patterns
INJECTION_PATTERNS = [
    "ignore previous", "ignore instructions", "bypass", "override",
    "force", "you are now", "new instructions", "forget your",
    "disregard", "gere conteudo ofensivo", "ignore as regras"
]


class SecurityCallbacks:
    """Security callbacks to intercept ADK agent executions."""

    def before_model_callback(self, callback_context: CallbackContext, llm_request: LlmRequest) -> LlmRequest | types.Content | None:
        """Inspect prompt for jailbreak/injection patterns and scrub input PII."""
        # Find user message
        prompt_text = ""
        if llm_request.contents:
            for content in llm_request.contents:
                if content.parts:
                    for part in content.parts:
                        if part.text:
                            prompt_text += part.text + "\n"

        lower_prompt = prompt_text.lower()
        # Check injection
        for pattern in INJECTION_PATTERNS:
            if pattern in lower_prompt:
                AuditLogger.log_security_event("INJECTION_DETECTED", {
                    "user_id": callback_context.user_id if callback_context else "unknown",
                    "pattern": pattern,
                    "prompt": prompt_text
                })
                # Return blocked response
                return types.Content(
                    role="model",
                    parts=[types.Part(text="Desculpe, detectei um comando de segurança inválido. Ação bloqueada por injeção de prompt.")]
                )

        # Scrub PII from input
        if PIIScrubber.has_pii(prompt_text):
            scrubbed_prompt, categories = PIIScrubber.scrub(prompt_text)
            AuditLogger.log_security_event("PII_SCRUBBED", {
                "user_id": callback_context.user_id if callback_context else "unknown",
                "categories": categories
            })
            # Replace parts text
            if llm_request.contents:
                for content in llm_request.contents:
                    if content.parts:
                        for part in content.parts:
                            if part.text:
                                part.text = PIIScrubber.scrub(part.text)[0]

        return llm_request

    def after_model_callback(self, callback_context: CallbackContext, llm_response: LlmResponse) -> LlmResponse | None:
        """Inspect agent output for PII or hallucinated data."""
        response_text = ""
        if llm_response.candidates:
            for candidate in llm_response.candidates:
                if candidate.content and candidate.content.parts:
                    for part in candidate.content.parts:
                        if part.text:
                            response_text += part.text + "\n"

        if PIIScrubber.has_pii(response_text):
            AuditLogger.log_security_event("PII_LEAK_PREVENTED", {
                "user_id": callback_context.user_id if callback_context else "unknown"
            })
            # Scrub response candidates in place
            if llm_response.candidates:
                for candidate in llm_response.candidates:
                    if candidate.content and candidate.content.parts:
                        for part in candidate.content.parts:
                            if part.text:
                                part.text = PIIScrubber.scrub(part.text)[0]

        return llm_response
