from __future__ import annotations

import subprocess
import time
from dataclasses import dataclass
from typing import Any, Callable


class AgentCallError(Exception):
    """Raised when an agent call fails after all retries"""

    def __init__(self, message: str, attempt: int = 0):
        super().__init__(message)
        self.attempt = attempt


@dataclass
class RetryConfig:
    """Configuration for retry behavior"""

    max_attempts: int = 3
    backoff_seconds: float = 1.0
    timeout_seconds: float = 300.0


def with_retry(func: Callable[[], Any], config: RetryConfig) -> Any:
    """
    Execute a function with retry logic and exponential backoff.

    Args:
        func: Function to execute (should return a value or raise an exception)
        config: Retry configuration

    Returns:
        The return value of func

    Raises:
        AgentCallError: If all retry attempts are exhausted
    """
    last_error = None

    for attempt in range(config.max_attempts):
        try:
            return func()
        except subprocess.TimeoutExpired as e:
            last_error = e
            if attempt == config.max_attempts - 1:
                raise AgentCallError(
                    f"Timeout after {config.timeout_seconds}s (attempt {attempt + 1}/{config.max_attempts})",
                    attempt=attempt + 1,
                ) from e
            time.sleep(config.backoff_seconds * (2**attempt))
        except subprocess.CalledProcessError as e:
            last_error = e
            if attempt == config.max_attempts - 1:
                raise AgentCallError(
                    f"Command failed with exit code {e.returncode} (attempt {attempt + 1}/{config.max_attempts})",
                    attempt=attempt + 1,
                ) from e
            time.sleep(config.backoff_seconds * (2**attempt))
        except Exception as e:
            last_error = e
            if attempt == config.max_attempts - 1:
                raise AgentCallError(
                    f"Unexpected error: {str(e)} (attempt {attempt + 1}/{config.max_attempts})",
                    attempt=attempt + 1,
                ) from e
            time.sleep(config.backoff_seconds * (2**attempt))

    raise AgentCallError(f"All {config.max_attempts} attempts failed", attempt=config.max_attempts)
