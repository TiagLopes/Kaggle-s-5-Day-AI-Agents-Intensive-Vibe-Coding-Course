# security/pii_scrubber.py
"""PII detection and scrubbing for MuseFlow."""

import re


class PIIScrubber:
    """PII scrubber to clean sensitive data from inputs and outputs."""

    # Regex patterns
    CPF_PATTERN = re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b|\b\d{11}\b")
    EMAIL_PATTERN = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b")
    PHONE_PATTERN = re.compile(
        r"\+?\d{1,4}?[-.\s]?\(?\d{1,3}?\)?[-.\s]?\d{3,4}[-.\s]?\d{4}\b"
    )
    CREDIT_CARD_PATTERN = re.compile(
        r"\b(?:\d[ -]*?){13,16}\b"
    )

    @classmethod
    def scrub(cls, text: str) -> tuple[str, list[str]]:
        """Scrub PII from text and return (clean_text, categories_found)."""
        if not text:
            return text, []

        categories = []
        cleaned = text

        # Check CPF
        if cls.CPF_PATTERN.search(cleaned):
            cleaned = cls.CPF_PATTERN.sub("[CPF REMOVIDO]", cleaned)
            categories.append("CPF")

        # Check Email
        if cls.EMAIL_PATTERN.search(cleaned):
            cleaned = cls.EMAIL_PATTERN.sub("[EMAIL REMOVIDO]", cleaned)
            categories.append("EMAIL")

        # Check Phone
        if cls.PHONE_PATTERN.search(cleaned):
            cleaned = cls.PHONE_PATTERN.sub("[TELEFONE REMOVIDO]", cleaned)
            categories.append("TELEFONE")

        # Check Credit Card
        if cls.CREDIT_CARD_PATTERN.search(cleaned):
            cleaned = cls.CREDIT_CARD_PATTERN.sub("[CARTAO REMOVIDO]", cleaned)
            categories.append("CARTAO_CREDITO")

        return cleaned, categories

    @classmethod
    def has_pii(cls, text: str) -> bool:
        """Quick check to see if text contains any PII."""
        if not text:
            return False
        return bool(
            cls.CPF_PATTERN.search(text) or
            cls.EMAIL_PATTERN.search(text) or
            cls.PHONE_PATTERN.search(text) or
            cls.CREDIT_CARD_PATTERN.search(text)
        )
