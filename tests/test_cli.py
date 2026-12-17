import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


CLI = Path(__file__).resolve().parents[1] / "roadmap"
BUNDLED = CLI.parent / "skills" / "openspec-roadmap" / "scripts" / "roadmap"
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

    def test_entrypoints_match_and_english_diagnostics(self):
        self.fake_tool({"root": {"path": str(self.root)}, "changes": []})
        for plan, command, expected in (
            (PLAN, "next", 0),
            (PLAN + "### M0.2: beta\n- Depends on: M9.1\n", "validate", 1),
            (PLAN, "status", 2),
        ):
            self.plan.write_text(plan)
            if expected == 2:
                (self.bin / "openspec").unlink()
            for json_mode in (False, True):
                results = [
                    subprocess.run([str(entry), command, "--root", str(self.root)] +
                                   (["--json"] if json_mode else []),
                                   cwd=self.bin, env=self.env, capture_output=True, text=True)
                    for entry in (CLI, BUNDLED)
                ]
                self.assertEqual([r.returncode for r in results], [expected, expected])
                self.assertEqual(results[0].stdout, results[1].stdout)
                for result in results:
                    self.assertIn("INFO" if expected == 0 else "ERROR", result.stderr)
                    self.assertNotIn(" INFO ", result.stdout)
                    if json_mode:
                        data = json.loads(result.stdout)
                        if expected == 1:
                            diagnostic = data["issues"][0]
                            self.assertIn("unknown dependency M9.1", diagnostic["message"])
                            self.assertEqual((diagnostic["file"], diagnostic["line"]), (str(self.plan), 5))
                        elif expected == 2:
                            self.assertIn("Cannot read OpenSpec", data["issues"][0]["message"])
                            self.assertEqual(data["next"], [])
                    elif expected == 0:
                        self.assertIn("Recommended:", result.stdout)
                    elif expected == 2:
                        self.assertIn("Cannot read OpenSpec", result.stdout)
        offline = self.human("validate")
        self.assertEqual(offline.returncode, 0)
        self.assertIn("warning:", offline.stdout)
        self.assertIn("Cannot read OpenSpec", offline.stdout)

    def test_reject_external_and_cyclic_plan_paths(self):
        self.fake_tool({"root": {"path": str(self.root)}, "changes": []})
        with tempfile.TemporaryDirectory() as external:
            external = Path(external)
            (external / "M0.md").write_text("## M0: Old\n- Priority: P0\n- Closed: done\n")
            archive = self.root / "openspec" / "roadmaps" / "archive"
            archive.parent.mkdir()
            for target, link in ((external, archive), (external / "M0.md", self.plan)):
                if link == self.plan:
                    link.unlink()
                link.symlink_to(target)
                for command in ("validate", "status", "next"):
                    code, data = self.run_cli(command)
                    self.assertEqual(code, 2)
                    self.assertEqual(data["next"], [])
                    self.assertEqual(data["issues"][0]["file"], str(link))
                link.unlink()
            self.plan.write_text(PLAN)
            archive.mkdir()
            link = archive / "M0.md"
            link.symlink_to(external / "M0.md")
            code, data = self.run_cli("next")
            self.assertEqual(code, 2)
            self.assertEqual(data["next"], [])
            self.assertEqual(data["issues"][0]["file"], str(link))
            link.unlink()
            link.symlink_to(link)
            code, data = self.run_cli("next")
            self.assertEqual(code, 2)
            self.assertEqual(data["issues"][0]["file"], str(link))
            link.unlink()
            archive.rmdir()
            archive.symlink_to(archive)
            code, data = self.run_cli("next")
            self.assertEqual(code, 2)
            self.assertEqual(data["issues"][0]["file"], str(archive))

    def test_in_tree_symlinks_remain_readable(self):
        real = self.root / "inside"
        real.mkdir()
        (real / "M0.md").write_text("## M0: Old\n- Priority: P0\n- Closed: done\n")
        archive = self.root / "openspec" / "roadmaps" / "archive"
        archive.parent.mkdir()
        archive.symlink_to(real)
        self.plan.write_text("## M1: New\n- Priority: P0\n")
        self.assertEqual(self.run_cli("validate")[0], 0)

    def test_only_history_next_shows_blocked_items(self):
        archive = self.root / "openspec" / "roadmaps" / "archive"
        archive.mkdir(parents=True)
        self.plan.write_text("# Roadmap\n")
        (archive / "M0.md").write_text(
            "## M0: Old\n- Priority: P0\n- Closed: done\n"
            "### M0.1: alpha\n### M0.2: beta\n- Depends on: M0.1\n"
            "### M0.3: gamma\n")
        self.fake_tool({"root": {"path": str(self.root)}, "changes": []})
        result = self.human("next")
        self.assertEqual(result.returncode, 0)
        self.assertIn("No current stages to schedule", result.stdout)
        self.assertIn("M0.2 beta", result.stdout)
        self.assertIn("waiting for: M0.1", result.stdout)
        self.assertNotIn("M0.3", result.stdout)
        self.assertNotIn("Recommended:", result.stdout)
        self.assertEqual(self.run_cli("next")[1]["next"], [])

    def test_manual_archive_preserves_dependency_and_sources(self):
        archived = "## M0: Phase\n- Priority: P0\n- Closed: done\n### M0.1: alpha\n- Outcome: passed\n"
        active = "## M1: Next\n- Priority: P1\n### M1.1: beta\n- Depends on: M0.1\n"
        self.plan.write_text(archived + active)
        self.fake_tool({"root": {"path": str(self.root)}, "changes": [
            {"name": "2026-01-01-alpha", "archived": True, "completedTasks": 1, "totalTasks": 1}]})
        for command in ("validate", "status", "next"):
            code, before = self.run_cli(command)
            self.assertEqual(code, 0, before)
        archive = self.root / "openspec" / "roadmaps" / "archive"
        self.assertEqual(self.plan.read_text(), archived + active)
        self.assertFalse(archive.exists())
        archive.mkdir(parents=True)
        (archive / "M0.md").write_text(archived)
        self.plan.write_text(active)
        for command in ("validate", "status", "next"):
            code, data = self.run_cli(command)
            self.assertEqual(code, 0, data)
        self.assertEqual(before["next"], data["next"])
        items = {i["id"]: i for i in data["items"]}
        self.assertEqual(items["M0.1"]["state"], "DONE")
        self.assertEqual(items["M0.1"]["file"], str(archive / "M0.md"))
        self.assertEqual(items["M0.1"]["line"], 4)
        self.assertEqual(items["M1.1"]["file"], str(self.plan))
        self.assertEqual(items["M1.1"]["state"], "READY")

    def test_archive_validation_and_empty_current(self):
        archive = self.root / "openspec" / "roadmaps" / "archive"
        archive.mkdir(parents=True)
        path = archive / "M0.md"
        self.plan.write_text("# Roadmap\n")
        path.write_text("## M0: Old\n- Priority: P0\n- Closed: done\n")
        self.fake_tool({"root": {"path": str(self.root)}, "changes": []})
        self.assertEqual(self.run_cli("next")[0], 0)
        self.assertIn("No current stages to schedule", self.human("next").stdout)
        path.write_text("## M0: Old\n- Priority: P0\n")
        code, data = self.run_cli("validate")
        self.assertEqual(code, 1)
        self.assertTrue(any(i["file"] == str(path) for i in data["issues"]))
        path.write_text("## M0: Old\n- Priority: P0\n- Closed: done\n### M0.1: alpha\n- Depends on: M1.1\n")
        self.plan.write_text("## M1: New\n- Priority: P0\n### M1.1: beta\n- Depends on: M0.1\n")
        code, data = self.run_cli("validate")
        self.assertEqual(code, 1)
        self.assertTrue(any("cycle" in i["message"] and i["file"] in (str(path), str(self.plan))
                            for i in data["issues"]))

    def test_archive_format_and_cross_file_diagnostics(self):
        archive = self.root / "openspec" / "roadmaps" / "archive"
        archive.mkdir(parents=True)
        path = archive / "M0.md"
        self.plan.write_text("## M1: New\n- Priority: P0\n")
        for name, text in [
            ("wrong.md", "## M0: Old\n- Priority: P0\n- Closed: done\n"),
            ("M0.md", "## M0: Old\n- Priority: P0\n- Closed: done\n## M2: Other\n- Priority: P1\n- Closed: done\n"),
            ("M0.md", "## M0: Old\n- Priority: P0\n- Closed:\n"),
        ]:
            candidate = archive / name
            candidate.write_text(text)
            code, data = self.run_cli("validate")
            self.assertEqual(code, 1)
            self.assertTrue(any(i["file"] == str(candidate) and i["line"] for i in data["issues"]))
            candidate.unlink()
        candidate = archive / "M2.md"
        candidate.write_text("# Archive\n\n## M0: Old\n- Priority: P0\n- Closed: done\n")
        code, data = self.run_cli("validate")
        self.assertEqual(code, 1)
        self.assertTrue(any(i["file"] == str(candidate) and i["line"] == 3
                            and "M0" in i["message"] and "M2" in i["message"] for i in data["issues"]))
        candidate.unlink()
        path.write_text("# Archive\n## M0: Old\n- Priority: P0\n- Closed: done\n"
                        "## M2: Other\n- Priority: P1\n- Closed: done\n")
        code, data = self.run_cli("validate")
        self.assertEqual(code, 1)
        self.assertTrue(any(i["file"] == str(path) and i["line"] == 5
                            and "M2" in i["message"] and "only one stage" in i["message"]
                            for i in data["issues"]))
        path.unlink()
        path.write_text("## M0: Old\n- Priority: P0\n- Closed: done\n### M0.1: alpha\n- Depends on: M9.1\n")
        code, data = self.run_cli("validate")
        self.assertEqual(code, 1)
        self.assertTrue(any(i["file"] == str(path) and i["line"] == 5 and "unknown dependency" in i["message"]
                            for i in data["issues"]))
        self.plan.write_text("## M0: Duplicate empty stage\n- Priority: P0\n")
        self.assertTrue(any("duplicate stage ID" in i["message"] for i in self.run_cli("validate")[1]["issues"]))

    def test_archived_predecessor_unlock_contract_and_read_only(self):
        archive = self.root / "openspec" / "roadmaps" / "archive"
        archive.mkdir(parents=True)
        path = archive / "M0.md"
        path.write_text("## M0: Old\n- Priority: P0\n- Closed: done\n### M0.1: alpha\n- Outcome: passed\n")
        self.plan.write_text("## M1: New\n- Priority: P0\n### M1.1: beta\n- Depends on: M0.1\n")
        for records, unlocked in [
            ([("2026-01-01-alpha", True, 1, 1)], True),
            ([("alpha", False, 1, 1)], False),
            ([("2026-01-01-alpha", True, 0, 0)], False),
            ([("2026-01-01-alpha", True, 1, 1), ("alpha", False, 0, 1)], False),
        ]:
            self.fake_tool({"root": {"path": str(self.root)}, "changes": [
                dict(name=n, archived=a, completedTasks=c, totalTasks=t) for n, a, c, t in records]})
            before = (self.plan.read_bytes(), path.read_bytes())
            for command in ("validate", "status", "next"):
                code, data = self.run_cli(command)
                self.assertEqual(code, 0)
            self.assertEqual("M1.1" in data["next"], unlocked)
            self.assertEqual(before, (self.plan.read_bytes(), path.read_bytes()))

    def test_archive_read_error_and_context_isolation(self):
        archive = self.root / "openspec" / "roadmaps" / "archive"
        archive.mkdir(parents=True)
        path = archive / "M0.md"
        path.write_bytes(b"\xff")
        code, data = self.run_cli("validate")
        self.assertEqual(code, 2)
        self.assertEqual(data["issues"][0]["file"], str(path))
        path.write_text("## M0: Old\n- Priority: P0\n- Closed: done\n### M0.1: alpha\n")
        self.plan.write_text("## M1: New\n- Priority: P0\n### M1.1: beta\n```\n")
        self.fake_tool({"root": {"path": str(self.root)}, "changes": []})
        code, data = self.run_cli("next")
        self.assertEqual(code, 0)
        self.assertEqual(data["next"], ["M1.1"])
        self.assertEqual({i["id"] for i in data["items"]}, {"M0.1", "M1.1"})

    def test_next_human_recommendations_and_status(self):
        self.plan.write_text(PLAN + """### M0.2: running
### M0.3: beta
### M0.4: blocked
- Depends on: M0.1
""")
        self.fake_tool({"root": {"path": str(self.root)}, "changes": [
            {"name": "running", "archived": False, "completedTasks": 1, "totalTasks": 2},
            {"name": "beta", "archived": False, "completedTasks": 0, "totalTasks": 2}]})
        result = self.human("next")
        self.assertEqual(result.returncode, 0)
        recommendations = [line for line in result.stdout.splitlines() if line.startswith("M0.")]
        self.assertEqual(recommendations, [
            "M0.2 running P0 continue",
            "M0.1 alpha P0 not yet created",
            "M0.3 beta P0 created",
        ])
        self.assertIn("M0.4", self.human("status").stdout)

    def test_next_human_review_blocked_and_done(self):
        self.plan.write_text(PLAN + "### M0.2: downstream\n- Depends on: M0.1\n")
        self.fake_tool({"root": {"path": str(self.root)}, "changes": [
            {"name": "alpha", "archived": False, "completedTasks": 1, "totalTasks": 1}]})
        result = self.human("next")
        self.assertIn("M0.1", result.stdout)
        self.assertIn("acceptance", result.stdout)
        self.assertIn("archive", result.stdout)
        self.assertIn("M0.2", result.stdout)
        self.assertIn("waiting", result.stdout)
        self.plan.write_text("## M0: Phase\n- Priority: P0\n### M0.1: alpha\n- Outcome: passed\n")
        self.fake_tool({"root": {"path": str(self.root)}, "changes": [
            {"name": "2026-01-01-alpha", "archived": True, "completedTasks": 1, "totalTasks": 1}]})
        self.assertIn("All complete", self.human("next").stdout)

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
                self.assertTrue(any("M0.1" in i["message"] and "same name" in i["message"]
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
