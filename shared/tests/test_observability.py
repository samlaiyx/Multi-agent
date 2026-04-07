from __future__ import annotations

import json
import sys
import unittest
from io import StringIO

from shared.observability import StructuredLogger, correlation_id, log_agent_call, log_agent_result


class TestStructuredLogger(unittest.TestCase):
    def setUp(self):
        self.logger = StructuredLogger("test_logger")
        self.original_stderr = sys.stderr

    def tearDown(self):
        sys.stderr = self.original_stderr

    def test_log_event_format(self):
        sys.stderr = StringIO()

        self.logger.log_event("test_event", key1="value1", key2=42)

        output = sys.stderr.getvalue()
        log_entry = json.loads(output.strip())

        self.assertEqual(log_entry["logger"], "test_logger")
        self.assertEqual(log_entry["event_type"], "test_event")
        self.assertEqual(log_entry["key1"], "value1")
        self.assertEqual(log_entry["key2"], 42)
        self.assertIn("timestamp", log_entry)
        self.assertIn("correlation_id", log_entry)

    def test_correlation_id_in_log(self):
        sys.stderr = StringIO()
        correlation_id.set("test-correlation-123")

        self.logger.log_event("test_event")

        output = sys.stderr.getvalue()
        log_entry = json.loads(output.strip())

        self.assertEqual(log_entry["correlation_id"], "test-correlation-123")

    def test_no_correlation_id(self):
        sys.stderr = StringIO()
        correlation_id.set("")

        self.logger.log_event("test_event")

        output = sys.stderr.getvalue()
        log_entry = json.loads(output.strip())

        self.assertEqual(log_entry["correlation_id"], "none")


class TestLogHelpers(unittest.TestCase):
    def setUp(self):
        self.logger = StructuredLogger("test_logger")
        self.original_stderr = sys.stderr

    def tearDown(self):
        sys.stderr = self.original_stderr

    def test_log_agent_call(self):
        sys.stderr = StringIO()

        log_agent_call(self.logger, "claude", "planner", "task-123")

        output = sys.stderr.getvalue()
        log_entry = json.loads(output.strip())

        self.assertEqual(log_entry["event_type"], "agent_call_start")
        self.assertEqual(log_entry["agent"], "claude")
        self.assertEqual(log_entry["role"], "planner")
        self.assertEqual(log_entry["task_id"], "task-123")

    def test_log_agent_result_success(self):
        sys.stderr = StringIO()

        log_agent_result(self.logger, "codex", "executor", "task-456", 1234.5, True)

        output = sys.stderr.getvalue()
        log_entry = json.loads(output.strip())

        self.assertEqual(log_entry["event_type"], "agent_call_end")
        self.assertEqual(log_entry["agent"], "codex")
        self.assertEqual(log_entry["role"], "executor")
        self.assertEqual(log_entry["task_id"], "task-456")
        self.assertEqual(log_entry["duration_ms"], 1234.5)
        self.assertTrue(log_entry["success"])
        self.assertEqual(log_entry["error"], "")

    def test_log_agent_result_failure(self):
        sys.stderr = StringIO()

        log_agent_result(self.logger, "claude", "reviewer", "task-789", 567.8, False, "Timeout error")

        output = sys.stderr.getvalue()
        log_entry = json.loads(output.strip())

        self.assertEqual(log_entry["event_type"], "agent_call_end")
        self.assertFalse(log_entry["success"])
        self.assertEqual(log_entry["error"], "Timeout error")


if __name__ == "__main__":
    unittest.main()
