import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


CLI = Path(__file__).resolve().parents[1] / "roadmap"
PLAN = "## M0: Phase\n- Priority: P0\n### M0.1: alpha\n"


class CliTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "openspec").mkdir()
        self.plan = self.root / "openspec" / "roadmap.md"
        self.plan.write_text(PLAN)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        (self.bin / "python3").symlink_to(sys.executable)
        self.env = dict(os.environ, PATH=str(self.bin))

    def run_cli(self, command, root=None):
        result = subprocess.run(
            [str(CLI), command, "--root", str(root or self.root), "--json"],
            env=self.env, capture_output=True, text=True,
        )
        return result.returncode, json.loads(result.stdout)

    def fake_tool(self, output):
        tool = self.bin / "openspec"
        tool.write_text("#!/bin/sh\nprintf '%s' '" + json.dumps(output) + "'\n")
        tool.chmod(0o755)

    def human(self, command):
        return subprocess.run([str(CLI), command, "--root", str(self.root)],
                              env=self.env, capture_output=True, text=True)

    def test_next_human_recommendations_and_status(self):
        self.plan.write_text(PLAN + """### M0.2: running
### M0.3: created
### M0.4: blocked
- Depends on: M0.1
""")
        self.fake_tool({"root": {"path": str(self.root)}, "changes": [
            {"name": "running", "archived": False, "completedTasks": 1, "totalTasks": 2},
            {"name": "created", "archived": False, "completedTasks": 0, "totalTasks": 2}]})
        result = self.human("next")
        self.assertEqual(result.returncode, 0)
        self.assertLess(result.stdout.index("M0.2"), result.stdout.index("M0.1"))
        self.assertIn("继续", result.stdout)
        self.assertIn("未创建", result.stdout)
        self.assertIn("已创建", result.stdout)
        self.assertNotIn("M0.4", result.stdout)
        self.assertIn("M0.4", self.human("status").stdout)

    def test_next_human_review_blocked_and_done(self):
        self.plan.write_text(PLAN + "### M0.2: downstream\n- Depends on: M0.1\n")
        self.fake_tool({"root": {"path": str(self.root)}, "changes": [
            {"name": "alpha", "archived": False, "completedTasks": 1, "totalTasks": 1}]})
        result = self.human("next")
        self.assertIn("M0.1", result.stdout)
        self.assertIn("验收", result.stdout)
        self.assertIn("归档", result.stdout)
        self.assertIn("M0.2", result.stdout)
        self.assertIn("等待", result.stdout)
        self.plan.write_text("## M0: Phase\n- Priority: P0\n### M0.1: alpha\n- Outcome: passed\n")
        self.fake_tool({"root": {"path": str(self.root)}, "changes": [
            {"name": "2026-01-01-alpha", "archived": True, "completedTasks": 1, "totalTasks": 1}]})
        self.assertIn("全部完成", self.human("next").stdout)

    def test_failure_logged_as_error_and_json_preserved(self):
        result = subprocess.run([str(CLI), "next", "--root", str(self.root), "--json"],
                                env=self.env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn("ERROR", result.stderr)
        self.assertTrue(json.loads(result.stdout)["issues"])
        self.assertNotIn("INFO", result.stderr)

    def test_validate_offline_and_missing(self):
        before = self.plan.read_bytes()
        code, data = self.run_cli("validate")
        self.assertEqual(code, 0)
        self.assertTrue(data["issues"])
        self.assertEqual(before, self.plan.read_bytes())
        self.plan.unlink()
        self.assertEqual(self.run_cli("validate")[0], 2)

    def test_validate_static_errors_offline(self):
        self.plan.write_text(PLAN + "### M0.1: duplicate\n")
        code, data = self.run_cli("validate")
        self.assertEqual(code, 1)
        self.assertTrue(any(i["severity"] == "error" and i["line"] for i in data["issues"]))

    def test_validate_unlinked_active(self):
        self.fake_tool({"root": {"path": str(self.root)}, "changes": [
            {"name": "other", "archived": False, "completedTasks": 0, "totalTasks": 1}]})
        code, data = self.run_cli("validate")
        self.assertEqual(code, 0)
        self.assertTrue(any("other" in i["message"] for i in data["issues"]))

    def test_status_missing_tool(self):
        code, data = self.run_cli("status")
        self.assertEqual(code, 2)
        self.assertEqual(data["next"], [])

    def test_states_dependencies_and_sort(self):
        self.plan.write_text("""## M0: Phase
- Priority: P0
### M0.1: done
- Outcome: passed
### M0.2: review
### M0.3: blocked
- Depends on: M0.1, M0.2
### M0.4: candidate
### M0.5: running
### M0.6: failed
- Outcome: failed
### M0.7: stopped
- Outcome: stopped
### M0.8: replaced
- Outcome: superseded
### M0.9: conflict
## M1: Closed
- Priority: P1
- Closed: finished
### M1.1: closed-item
""")
        records = [
            ("2026-01-01-done", True, 2, 2), ("review", False, 2, 2),
            ("running", False, 1, 2), ("2026-01-01-failed", True, 1, 1),
            ("conflict", False, 0, 1), ("2026-01-01-conflict", True, 1, 1),
        ]
        self.fake_tool({"root": {"path": str(self.root)}, "changes": [
            dict(name=n, archived=a, completedTasks=c, totalTasks=t) for n, a, c, t in records]})
        code, data = self.run_cli("next")
        self.assertEqual(code, 0)
        items = {i["id"]: i for i in data["items"]}
        self.assertEqual(items["M0.1"]["state"], "DONE")
        self.assertEqual(items["M0.2"]["state"], "REVIEW")
        self.assertEqual(items["M0.3"]["blocked_by"], ["M0.2"])
        self.assertEqual(items["M0.3"]["state"], "BLOCKED")
        self.assertEqual(items["M0.9"]["state"], "UNKNOWN")
        self.assertFalse(items["M0.4"]["created"])
        self.assertNotIn("M1.1", data["next"])
        self.assertEqual(data["next"], ["M0.5", "M0.4"])
        for item_id in ("M0.6", "M0.7", "M0.8"):
            self.assertNotIn(item_id, data["next"])

    def test_conflicting_records_override_negative_outcomes(self):
        for outcome in ("failed", "stopped", "superseded"):
            with self.subTest(outcome=outcome):
                self.plan.write_text(PLAN + f"- Outcome: {outcome}\n"
                                     "### M0.2: downstream\n- Depends on: M0.1\n")
                self.fake_tool({"root": {"path": str(self.root)}, "changes": [
                    {"name": "alpha", "archived": False, "completedTasks": 0, "totalTasks": 1},
                    {"name": "2026-01-01-alpha", "archived": True, "completedTasks": 1, "totalTasks": 1}]})
                code, data = self.run_cli("status")
                self.assertEqual(code, 0)
                self.assertEqual(data["items"][0]["state"], "UNKNOWN")
                self.assertEqual(data["items"][0]["outcome"], outcome)
                self.assertTrue(any("M0.1" in i["message"] and "同名" in i["message"]
                                    for i in data["issues"]))
                self.assertEqual(data["items"][1]["blocked_by"], ["M0.1"])
                self.assertEqual(data["next"], [])

    def test_tool_data_failure_and_wrong_root(self):
        self.fake_tool({"root": {"path": str(self.root.parent)}, "changes": []})
        self.assertEqual(self.run_cli("next")[0], 2)
        self.fake_tool({"root": {"path": str(self.root)}, "changes": [{"name": "alpha"}]})
        self.assertEqual(self.run_cli("status")[0], 2)
        (self.bin / "openspec").write_text("#!/bin/sh\nprintf invalid")
        code, data = self.run_cli("next")
        self.assertEqual(code, 2)
        self.assertEqual(data["next"], [])

    def test_timeout_and_invalid_plan_never_recommend(self):
        tool = self.bin / "openspec"
        tool.write_text("#!/bin/sh\nexec /bin/sleep 11\n")
        tool.chmod(0o755)
        code, data = self.run_cli("next")
        self.assertEqual((code, data["next"]), (2, []))
        self.assertTrue(any("timed out" in i["message"] for i in data["issues"]))
        self.plan.write_text(PLAN + "### M0.1: duplicate\n")
        code, data = self.run_cli("next")
        self.assertEqual((code, data["next"]), (1, []))

    def test_archived_without_outcome_does_not_unlock(self):
        self.plan.write_text(PLAN + "### M0.2: downstream\n- Depends on: M0.1\n")
        self.fake_tool({"root": {"path": str(self.root)}, "changes": [
            {"name": "2026-01-01-alpha", "archived": True, "completedTasks": 1, "totalTasks": 1}]})
        code, data = self.run_cli("status")
        self.assertEqual(code, 0)
        self.assertEqual([i["state"] for i in data["items"]], ["REVIEW", "BLOCKED"])
        self.assertEqual(data["next"], [])

    def test_cross_phase_priority_and_multiple_blockers(self):
        self.plan.write_text("""## M0: Later
- Priority: P2
### M0.1: later-running
### M0.2: later-candidate
## M1: Earlier
- Priority: P0
### M1.1: first
### M1.2: second
### M1.3: blocked
- Depends on: M0.1, M1.1
""")
        self.fake_tool({"root": {"path": str(self.root)}, "changes": [
            {"name": "later-running", "archived": False, "completedTasks": 1, "totalTasks": 2}]})
        code, data = self.run_cli("next")
        self.assertEqual(code, 0)
        self.assertEqual(data["next"], ["M1.1", "M1.2", "M0.1", "M0.2"])
        self.assertEqual(data["items"][-1]["blocked_by"], ["M0.1", "M1.1"])


if __name__ == "__main__":
    unittest.main()
