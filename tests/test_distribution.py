import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[1] / "skills" / "openspec-roadmap"


class DistributionTests(unittest.TestCase):
    def test_copied_skill_runs_from_another_directory_read_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            installed = base / "installed" / SKILL.name
            shutil.copytree(SKILL, installed, symlinks=True)
            self.assertTrue((installed / "SKILL.md").is_file())
            self.assertTrue((installed / "references" / "format.md").is_file())
            self.assertFalse((installed / "LICENSE").is_symlink())
            self.assertEqual((installed / "LICENSE").read_bytes(),
                             (SKILL.parents[1] / "LICENSE").read_bytes())
            project = base / "project"
            (project / "openspec").mkdir(parents=True)
            shutil.copyfile(installed / "assets" / "roadmap.md", project / "openspec" / "roadmap.md")
            elsewhere = base / "elsewhere"
            elsewhere.mkdir()
            bin_dir = base / "bin"
            bin_dir.mkdir()
            fake = bin_dir / "openspec"
            fake.write_text(
                f"#!{sys.executable}\nimport json, os\n"
                "print(json.dumps({'root': {'path': os.getcwd()}, 'changes': []}))\n"
            )
            fake.chmod(0o755)
            before = {p.relative_to(project): p.read_bytes()
                      for p in project.rglob("*") if p.is_file()}
            result = subprocess.run(
                [sys.executable, str(installed / "scripts" / "roadmap"),
                 "next", "--root", str(project), "--json"],
                cwd=elsewhere, env=dict(os.environ, PATH=str(bin_dir)),
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            data = json.loads(result.stdout)
            self.assertEqual(data["next"], ["M0.1"])
            items = {item["id"]: item for item in data["items"]}
            self.assertEqual(items["M0.2"]["state"], "BLOCKED")
            self.assertEqual(items["M0.2"]["blocked_by"], ["M0.1"])
            after = {p.relative_to(project): p.read_bytes()
                     for p in project.rglob("*") if p.is_file()}
            self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()
