from __future__ import annotations

import unittest
from unittest.mock import Mock, patch
import subprocess
import time

from shared.resilience import AgentCallError, RetryConfig, with_retry


class TestRetryConfig(unittest.TestCase):
    def test_default_values(self):
        config = RetryConfig()
        self.assertEqual(config.max_attempts, 3)
        self.assertEqual(config.backoff_seconds, 1.0)
        self.assertEqual(config.timeout_seconds, 300.0)

    def test_custom_values(self):
        config = RetryConfig(max_attempts=5, backoff_seconds=2.0, timeout_seconds=600.0)
        self.assertEqual(config.max_attempts, 5)
        self.assertEqual(config.backoff_seconds, 2.0)
        self.assertEqual(config.timeout_seconds, 600.0)


class TestWithRetry(unittest.TestCase):
    def test_success_on_first_attempt(self):
        mock_func = Mock(return_value="success")
        config = RetryConfig(max_attempts=3)

        result = with_retry(mock_func, config)

        self.assertEqual(result, "success")
        self.assertEqual(mock_func.call_count, 1)

    def test_success_after_retry(self):
        mock_func = Mock(side_effect=[subprocess.TimeoutExpired("cmd", 1), "success"])
        config = RetryConfig(max_attempts=3, backoff_seconds=0.01)

        result = with_retry(mock_func, config)

        self.assertEqual(result, "success")
        self.assertEqual(mock_func.call_count, 2)

    def test_timeout_exhausted(self):
        mock_func = Mock(side_effect=subprocess.TimeoutExpired("cmd", 1))
        config = RetryConfig(max_attempts=3, backoff_seconds=0.01)

        with self.assertRaises(AgentCallError) as ctx:
            with_retry(mock_func, config)

        self.assertIn("Timeout", str(ctx.exception))
        self.assertEqual(ctx.exception.attempt, 3)
        self.assertEqual(mock_func.call_count, 3)

    def test_called_process_error_exhausted(self):
        mock_func = Mock(side_effect=subprocess.CalledProcessError(1, "cmd"))
        config = RetryConfig(max_attempts=2, backoff_seconds=0.01)

        with self.assertRaises(AgentCallError) as ctx:
            with_retry(mock_func, config)

        self.assertIn("exit code 1", str(ctx.exception))
        self.assertEqual(ctx.exception.attempt, 2)
        self.assertEqual(mock_func.call_count, 2)

    def test_generic_exception_exhausted(self):
        mock_func = Mock(side_effect=ValueError("test error"))
        config = RetryConfig(max_attempts=2, backoff_seconds=0.01)

        with self.assertRaises(AgentCallError) as ctx:
            with_retry(mock_func, config)

        self.assertIn("Unexpected error", str(ctx.exception))
        self.assertEqual(mock_func.call_count, 2)

    @patch("time.sleep")
    def test_exponential_backoff(self, mock_sleep):
        mock_func = Mock(side_effect=[subprocess.TimeoutExpired("cmd", 1), subprocess.TimeoutExpired("cmd", 1), "success"])
        config = RetryConfig(max_attempts=3, backoff_seconds=1.0)

        result = with_retry(mock_func, config)

        self.assertEqual(result, "success")
        # First retry: 1.0 * 2^0 = 1.0, Second retry: 1.0 * 2^1 = 2.0
        self.assertEqual(mock_sleep.call_count, 2)
        mock_sleep.assert_any_call(1.0)
        mock_sleep.assert_any_call(2.0)


if __name__ == "__main__":
    unittest.main()
