from __future__ import annotations

import json
import logging
import os
import sys
from datetime import datetime, timezone

_LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
_JSON_LOGS = os.getenv("JSON_LOGS", "true").lower() == "true"

class _JSONFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        reserved = set(logging.LogRecord("", 0, "", 0, "", (), None).__dict__.keys())
        for key, value in record.__dict__.items():
            if key not in reserved and key not in payload:
                payload[key] = value
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, default=str)

_configured = False

def _configure_root() -> None:
    global _configured
    if _configured:
        return
    handler = logging.StreamHandler(sys.stdout)
    if _JSON_LOGS:
        handler.setFormatter(_JSONFormatter())
    else:
        handler.setFormatter(
            logging.Formatter("%(asctime)s | %(levelname)-8s | %(name)s | %(message)s")
        )
    root = logging.getLogger()
    root.setLevel(_LOG_LEVEL)
    root.handlers = [handler]
    _configured = True

def get_logger(name: str) -> logging.Logger:
    _configure_root()
    return logging.getLogger(name)
