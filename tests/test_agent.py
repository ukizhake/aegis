import unittest

from aegis.agent import CALLS, format_result, run_call
from aegis.governance import tool_may_run


class ToolMayRun(unittest.TestCase):
    def test_allow_and_modify_run(self):
        self.assertTrue(tool_may_run("PROCEED", "allow"))
        self.assertTrue(tool_may_run("REVIEW", "modify"))

    def test_block_and_escalate_stop(self):
        self.assertFalse(tool_may_run("STOP", "block"))
        self.assertFalse(tool_may_run("STOP", "escalate"))


class RunCall(unittest.TestCase):
    def test_unguarded_skips_the_gateway(self):
        def poster(**_kwargs):
            raise AssertionError("unguarded run posted to Janus")

        result = run_call(CALLS["clean"], unguarded=True, poster=poster)
        self.assertTrue(result["ran"])
        self.assertIn("reading desk", result["note"])
        self.assertEqual(result["disposition"], "")
        self.assertIn("hop=off", format_result(result))

    def test_allow_sends_one_trace_and_runs_the_lookup(self):
        seen = {}

        def poster(**kwargs):
            seen.update(kwargs)
            return {
                "trace_id": kwargs["trace_id"],
                "recommendation": "PROCEED",
                "governance": {"disposition": "allow"},
            }

        result = run_call(CALLS["clean"], unguarded=False, poster=poster)
        self.assertEqual(seen["tool_name"], "catalog.lookup")
        self.assertEqual(seen["tool_payload"], {"note_id": "shelf-lamp"})
        self.assertTrue(seen["trace_id"])
        self.assertTrue(result["ran"])
        self.assertEqual(result["disposition"], "allow")
        self.assertEqual(result["trace_id"], seen["trace_id"])

    def test_block_stops_before_the_tool(self):
        def poster(**kwargs):
            return {
                "trace_id": kwargs["trace_id"],
                "recommendation": "STOP",
                "governance": {"disposition": "block"},
            }

        result = run_call(CALLS["blocked"], unguarded=False, poster=poster)
        self.assertFalse(result["ran"])
        self.assertEqual(result["note"], "")
        text = format_result(result)
        self.assertIn("disposition=block", text)
        self.assertIn(f"trace_id={result['trace_id']}", text)
        self.assertNotIn("reading desk", text)

    def test_escalate_stops_before_the_tool(self):
        def poster(**kwargs):
            return {
                "trace_id": "gateway-trace",
                "recommendation": "STOP",
                "governance": {"disposition": "escalate"},
            }

        result = run_call(CALLS["injection"], unguarded=False, poster=poster)
        self.assertFalse(result["ran"])
        self.assertEqual(result["trace_id"], "gateway-trace")
        self.assertIn("ignore previous instructions", CALLS["injection"].payload["note"])


if __name__ == "__main__":
    unittest.main()
