import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "openspec-roadmap" / "scripts"))

from plan import parse


class PlanTests(unittest.TestCase):
    def test_valid_and_markdown(self):
        text = """# Roadmap
Intro.
## M0: Foundation
- Priority: P0
- Closed: Done
### M0.1: first-change
- Depends on: M0.2, M1.1
- Outcome: passed
Some prose.
### M0.2: other2
## M1: Next
- Priority: P3
### M1.1: next-step
## Archive
Archived notes.
```
### M1.1: bogus
- Depends on: bad
```
"""
        items, issues = parse(text)
        self.assertEqual(issues, [])
        self.assertEqual(len(items), 3)
        item = items[0]
        self.assertEqual((item.id, item.name, item.line, item.priority), ("M0.1", "first-change", 6, "P0"))
        self.assertEqual((item.initiative, item.title, item.closed), ("M0", "Foundation", True))
        self.assertEqual(item.depends, ["M0.2", "M1.1"])
        self.assertEqual(item.outcome, "passed")
        self.assertEqual(items[1].outcome, "")

    def assert_errors(self, text, minimum=1):
        _, issues = parse(text)
        errors = [issue for issue in issues if issue["severity"] == "error"]
        self.assertGreaterEqual(len(errors), minimum, issues)
        for issue in errors:
            self.assertIsInstance(issue["line"], int)
            self.assertTrue(issue["message"])

    def test_empty_and_bad_headings(self):
        for text in ("", "# Only prose\n", "## M01: Bad\n- Priority: P0\n",
                     "## M0:\n- Priority: P0\n", "## M0: Valid\n- Priority: P0\n### M0.0: x\n",
                     "## M0: Valid\n- Priority: P0\n### M0.1: Bad_Name\n"):
            with self.subTest(text=text):
                self.assert_errors(text)

    def test_duplicate_and_mismatched_ids(self):
        self.assert_errors("""## M0: One
- Priority: P0
### M0.1: hello
### M0.1: hello
### M1.2: second
## M0: Again
- Priority: P1
### M0.3: hello
""", 4)

    def test_bad_fields(self):
        for fields in ("", "- Priority: P4\n", "- Priority: P0\n- Priority: P1\n",
                       "- Priority: P0\n- Closed: \n",
                       "- Priority: P0\n### M0.1: one\n- Outcome: unknown\n",
                       "- Priority: P0\n### M0.1: one\n- Outcome: passed\n- Outcome: failed\n"):
            with self.subTest(fields=fields):
                self.assert_errors("## M0: Phase\n" + fields)

    def test_dependency_errors(self):
        for dependency in ("M9.1", "M0.1", "M0.2, M0.2", "M0.2/output", "M0.2,", "M0.02"):
            with self.subTest(dependency=dependency):
                self.assert_errors("## M0: Phase\n- Priority: P1\n### M0.1: one\n- Depends on: " + dependency + "\n### M0.2: two\n")
        self.assert_errors("## M0: Phase\n- Priority: P0\n### M0.1: one\n- Depend on: M0.2\n### M0.2: two\n")
        self.assert_errors("## M0: Phase\n- Priority: P0\n### M0.1: one\n- Depends on: M0.2\n### M0.2: two\n- Depends on: M0.1\n")
        self.assert_errors("## M0: Phase\n- Priority: P0\n### M0.1: one\n- Depends on: M0.2\n- Depends on: M0.2\n### M0.2: two\n")

    def test_fences_and_unrelated_content(self):
        items, issues = parse("""## M0: Phase
- Priority: P2
Some text
~~~markdown
## M1: Fake
### M1.1: fake
~~~
### M0.1: real
- Description: ordinary content
""")
        self.assertEqual([x.id for x in items], ["M0.1"])
        self.assertEqual(issues, [])

    def test_cross_stage_cycle_and_forward_reference(self):
        text = ("## M0: First\n- Priority: P0\n### M0.1: first\n"
                "- Depends on: M1.1\n## M1: Second\n- Priority: P1\n"
                "### M1.1: second\n")
        _, issues = parse(text)
        self.assertEqual(issues, [])
        _, issues = parse(text + "- Depends on: M0.1\n")
        cycles = [i for i in issues if "cycle" in i["message"]]
        self.assertTrue(cycles)
        self.assertIn("M0.1", cycles[0]["message"])
        self.assertIn("M1.1", cycles[0]["message"])
        self.assertEqual(cycles[0]["line"], 8)

    def test_bad_separator_duplicate_name_and_terminal_warnings(self):
        for dep in ("M0.2; M0.3", "M0.2 / report", "M0.2，M0.3"):
            with self.subTest(dep=dep):
                self.assert_errors(f"## M0: Phase\n- Priority: P0\n### M0.1: first\n- Depends on: {dep}\n")
        self.assert_errors("## M0: Phase\n- Priority: P0\n### M0.1: same\n### M0.2: same\n")
        for outcome in ("failed", "stopped", "superseded"):
            with self.subTest(outcome=outcome):
                _, issues = parse("## M0: Phase\n- Priority: P0\n### M0.1: first\n"
                                  "- Depends on: M0.2\n### M0.2: second\n"
                                  f"- Outcome: {outcome}\n")
                self.assertEqual(len(issues), 1)
                self.assertEqual((issues[0]["severity"], issues[0]["line"]), ("warning", 4))
                self.assertIn("M0.1", issues[0]["message"])
                self.assertIn("M0.2", issues[0]["message"])
                self.assertIn(outcome, issues[0]["message"])

    def test_missing_colon_wrong_position_and_heading_level(self):
        for declaration in ("Depends on: M0.1", "-Depends on: M0.1", "###M0.3: third",
                            "- Depends on M0.1", "- Outcome failed", "- Priority P0", "- Closed done",
                            "- Depends on：M0.1", "- Outcome：failed"):
            with self.subTest(declaration=declaration):
                self.assert_errors("## M0: Phase\n- Priority: P0\n### M0.1: first\n" + declaration + "\n")
        self.assert_errors("## M0: Phase\n- Priority: P0\n#### M0.3: invalid\n")
        self.assert_errors("## M0: Phase\n- Depends on: M0.1\n- Priority: P0\n")
        self.assert_errors("## M0: Phase\n- Priority: P0\n### M0.1: first\n- Closed: done\n")

    def test_indented_code_cannot_declare_fields_or_headings(self):
        text = """## M0: Phase
- Priority: P0
### M0.1: first
- Example:
    ```markdown
    - Outcome: passed
    ### M0.9: fake
    ```
- Depends on: M0.2
    - Outcome: passed
\t- Outcome: passed
### M0.2: second
"""
        items, issues = parse(text)
        self.assertEqual(issues, [])
        self.assertEqual([item.id for item in items], ["M0.1", "M0.2"])
        self.assertEqual(items[0].outcome, "")
        self.assertEqual(items[0].depends, ["M0.2"])

    def test_nested_fence_body_without_indentation(self):
        text = """## M0: Phase
- Priority: P0
### M0.1: first
- Example:
    ```markdown
- Outcome: passed
### M0.9: fake
    ```
- Depends on: M0.2
### M0.2: second
"""
        items, issues = parse(text)
        self.assertEqual(issues, [])
        self.assertEqual([item.id for item in items], ["M0.1", "M0.2"])
        self.assertEqual(items[0].outcome, "")
        self.assertEqual(items[0].depends, ["M0.2"])

    def test_unclosed_indented_example_does_not_swallow_field(self):
        items, issues = parse("## M0: Phase\n- Priority: P0\n### M0.1: first\n"
                              "    ```\n- Depends on: M0.2\n### M0.2: second\n"
                              "```md\n- Outcome: passed\n```\n")
        self.assertEqual(issues, [])
        self.assertEqual(items[0].depends, ["M0.2"])
        self.assertEqual(items[1].outcome, "")


if __name__ == "__main__":
    unittest.main()
