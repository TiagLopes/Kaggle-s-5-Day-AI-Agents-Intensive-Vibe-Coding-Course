# security/guardrails.py
"""Content guardrails and validation for MuseFlow."""

from security.pii_scrubber import PIIScrubber

# Basic list of offensive / hate speech terms in PT and EN
OFFENSIVE_TERMS = [
    "ódio", "hate", "racismo", "xenofobia", "nazismo", "fascismo",
    "slur", "xingamento", "inútil", "imbecil", "idiota", "droga",
]


class InputGuardrail:
    """Validates and sanitizes user input."""

    @classmethod
    def validate_text_length(cls, text: str, max_length: int = 2000) -> tuple[bool, str]:
        """Validate input length."""
        if not text:
            return True, ""
        if len(text) > max_length:
            return False, f"O texto excede o limite máximo de {max_length} caracteres."
        return True, ""

    @classmethod
    def sanitize_text(cls, text: str) -> str:
        """Strip dangerous characters and trim whitespace."""
        if not text:
            return ""
        # Simple sanitization
        sanitized = re_clean = "".join(ch for ch in text if ch.isalnum() or ch in " \n\r\t.,!?-()_@#$&*[]:;\"'/")
        return sanitized.strip()

    @classmethod
    def check_inappropriate_content(cls, text: str) -> tuple[bool, list[str]]:
        """Check for offensive language."""
        if not text:
            return True, []

        violations = []
        lower_text = text.lower()
        for term in OFFENSIVE_TERMS:
            if term in lower_text:
                violations.append(term)

        return len(violations) == 0, violations


class OutputGuardrail:
    """Validates agent responses before showing to the user."""

    @classmethod
    def validate_lyrics(cls, text: str) -> tuple[bool, list[str]]:
        """Validate generated lyrics for PII or offensive language."""
        if not text:
            return True, []

        violations = []
        # Check PII
        if PIIScrubber.has_pii(text):
            violations.append("PII_DETECTED")

        # Check offensive language
        is_clean, term_violations = InputGuardrail.check_inappropriate_content(text)
        if not is_clean:
            violations.extend(term_violations)

        return len(violations) == 0, violations

    @classmethod
    def validate_response(cls, text: str) -> tuple[bool, str]:
        """Ensure no PII leaked in response."""
        if not text:
            return True, text

        scrubbed, found = PIIScrubber.scrub(text)
        if found:
            return False, scrubbed
        return True, text
