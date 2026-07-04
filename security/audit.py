# security/audit.py
"""Structured audit logging for MuseFlow."""

import logging
import json
import uuid
from datetime import datetime
from data.database import add_audit_entry, get_audit_log

# Setup logger
logger = logging.getLogger("museflow.audit")
logger.setLevel(logging.INFO)
handler = logging.StreamHandler()
formatter = logging.Formatter('{"time": "%(asctime)s", "level": "%(levelname)s", "message": %(message)s}')
handler.setFormatter(formatter)
if not logger.handlers:
    logger.addHandler(handler)


class AuditLogger:
    """Structured operational and security audit logger."""

    @classmethod
    def log(cls, user_id: str, action: str, entity_type: str, entity_id: str, details: dict = None):
        """Log an action to console and database."""
        details = details or {}
        details.update({
            "entity_type": entity_type,
            "entity_id": entity_id
        })

        entry = {
            "id": f"audit-{uuid.uuid4().hex[:8]}",
            "timestamp": datetime.now().isoformat(),
            "user_id": user_id,
            "action": action,
            "details": details
        }

        # Print structured JSON to console
        logger.info(json.dumps(entry))

        # Write to SQLite database
        try:
            add_audit_entry(entry)
        except Exception as e:
            logger.error(json.dumps({
                "error": "Failed to write audit entry to DB",
                "details": str(e)
            }))

    @classmethod
    def log_security_event(cls, event_type: str, details: dict):
        """Log a security event."""
        cls.log(
            user_id=details.get("user_id", "system"),
            action=event_type,
            entity_type="security",
            entity_id=details.get("ip_address", "local"),
            details=details
        )

    @classmethod
    def get_recent(cls, limit: int = 50) -> list[dict]:
        """Retrieve recent audit logs."""
        try:
            return get_audit_log(limit)
        except Exception as e:
            logger.error(json.dumps({
                "error": "Failed to retrieve audit logs from DB",
                "details": str(e)
            }))
            return []
