from __future__ import annotations

import json
import sys
from contextvars import ContextVar
from datetime import datetime, timezone
from typing import Any

# Correlation ID for tracing requests across agents
correlation_id: ContextVar[str] = ContextVar("correlation_id", default="")


class StructuredLogger:
    """Logger that outputs structured JSON events"""

    def __init__(self, name: str):
        self.name = name

    def log_event(self, event_type: str, **kwargs: Any) -> None:
        """
        Log a structured JSON event to stderr.

        Args:
            event_type: Type of event (e.g., "agent_call_start", "agent_call_end")
            **kwargs: Additional fields to include in the log entry
        """
        payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "correlation_id": correlation_id.get() or "none",
            "logger": self.name,
            "event_type": event_type,
            **kwargs,
        }
        # Output to stderr to keep stdout clean for actual results
        print(json.dumps(payload, ensure_ascii=False), file=sys.stderr)


def log_agent_call(logger: StructuredLogger, agent: str, role: str, task_id: str) -> None:
    """Helper to log agent call start"""
    logger.log_event("agent_call_start", agent=agent, role=role, task_id=task_id)


def log_agent_result(
    logger: StructuredLogger, agent: str, role: str, task_id: str, duration_ms: float, success: bool, error: str = ""
) -> None:
    """Helper to log agent call completion"""
    logger.log_event(
        "agent_call_end",
        agent=agent,
        role=role,
        task_id=task_id,
        duration_ms=duration_ms,
        success=success,
        error=error,
    )
