"""Run with: python3 projects/dashboard/test_build.py"""
import contextlib
import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build  # noqa: E402

GOOD = """# Shop

Stage: Plan
State: Active
Updated: 2026-12-23 14:05 UTC
Next: Approve the plan

Working:
- 2026-12-23 14:05 UTC | Planner | planner | Writing the plan

Needs you:
- 2026-12-23 | Approve plan.md?

Done:
- 2026-12-23 | Brief written
- 2026-12-22 | Idea noted
"""
TEAMS = """# Teams
| Team | Status | Agents |
|---|---|---|
| Orchestrator | Ready | `CLAUDE.md` |
| **Planner** | Ready | Planner (new), Trend Researcher ★, Helper (optional) |
| Lawyers | Later | Legal Document Review |

After the table.
"""


class Base(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        (self.root / "docs").mkdir()
        (self.root / "docs/teams.md").write_text(TEAMS, encoding="utf-8")
        (self.root / "projects").mkdir()
        self.out = self.root / "page.html"

    def add(self, name, status=GOOD):
        folder = self.root / "projects" / name
        folder.mkdir()
        if status is not None:
            (folder / "STATUS.md").write_text(status, encoding="utf-8")
        return folder

    def page(self):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            build.main(["--root", str(self.root), "--out", str(self.out)])
        html = self.out.read_text(encoding="utf-8")
        return html, json.loads(re.search(r"const DATA=(.*);\n", html).group(1))


class Status(unittest.TestCase):
    def test_good(self):
        p = build.parse_status(GOOD, {"Planner"})
        self.assertEqual((p["name"], p["stage"], p["state"]), ("Shop", "Plan", "Active"))
        self.assertEqual(p["working"],
                         [["2026-12-23 14:05 UTC", "Planner", "planner", "Writing the plan"]])
        self.assertEqual(p["needs"], [["2026-12-23", "Approve plan.md?"]])
        self.assertEqual(len(p["done"]), 2)

    def test_none_is_skipped(self):
        text = GOOD.replace("- 2026-12-23 | Approve plan.md?", "- none")
        self.assertEqual(build.parse_status(text)["needs"], [])

    def test_broken(self):
        changes = {
            "stage": ("Stage: Plan", "Stage: Planning"),
            "state": ("State: Active", "State: active"),
            "missing field": ("State: Active\n", ""),
            "field order": ("Stage: Plan\nState: Active", "State: Active\nStage: Plan"),
            "empty field": ("Next: Approve the plan", "Next: "),
            "missing heading": ("Needs you:\n- 2026-12-23 | Approve plan.md?\n", ""),
            "impossible date": ("2026-12-23 | Approve", "2026-02-30 | Approve"),
            "short date": ("2026-12-23 | Approve", "2026-12-3 | Approve"),
            "impossible time": ("Updated: 2026-12-23 14:05", "Updated: 2026-12-23 25:05"),
            "no UTC": ("14:05 UTC\nNext", "14:05\nNext"),
            "team": ("| Planner |", "| Plumbers |"),
            "agent": ("| planner |", "| the planner |"),
            "extra |": ("Brief written", "Brief | written"),
            "tight |": ("Brief written", "Brief|written"),
            "| in Next": ("Approve the plan", "Approve | the plan"),
            "empty list": ("- 2026-12-23 | Approve plan.md?\n", ""),
            "none with items": ("Done:\n", "Done:\n- none\n"),
            "oldest first": ("- 2026-12-22", "- 2026-12-24"),
            "stray line": ("Idea noted\n", "Idea noted\nHello\n"),
            "no title": ("# Shop\n", ""),
        }
        for label, (old, new) in changes.items():
            with self.subTest(label):
                self.assertIn(old, GOOD)
                with self.assertRaises(build.Bad):
                    build.parse_status(GOOD.replace(old, new, 1), {"Planner"})


class Page(Base):
    def test_no_projects(self):
        (self.root / "projects/README.md").write_text("x")
        self.assertEqual(self.page()[1]["projects"], [])

    def test_bad_ones_still_appear(self):
        self.add("good")
        self.add("missing", None)
        self.add("empty", "")
        self.add("binary", None).joinpath("STATUS.md").write_bytes(b"\xff\xfe\x00")
        self.add("folder", None).joinpath("STATUS.md").mkdir()
        errors = {p["name"]: p.get("error") for p in self.page()[1]["projects"]}
        self.assertEqual(set(errors), {"Shop", "missing", "empty", "binary", "folder"})
        self.assertEqual(errors["missing"], "STATUS.md is missing.")
        self.assertIsNone(errors.pop("Shop"))
        self.assertTrue(all(errors.values()))

    def test_hostile_text(self):
        nasty = "</script><script>alert(1)</script> \"'` ${x} \u2028 <!--"
        self.add("bad", GOOD.replace("# Shop", "# " + nasty))
        html, data = self.page()
        self.assertEqual(data["projects"][0]["name"], nasty)
        self.assertEqual(html.count("</script>"), 1)
        self.assertNotIn("<script>alert", html)

    def test_files(self):
        folder = self.add("shop")
        for name in (".env", "dashboard.html", "plan.md"):
            (folder / name).write_text("x")
        (folder / "__pycache__").mkdir()
        (folder / "link.md").symlink_to(folder / "plan.md")
        self.assertEqual(self.page()[1]["projects"][0]["files"], ["plan.md", "STATUS.md"])

    def test_teams(self):
        self.assertEqual(self.page()[1]["teams"], [
            ["Orchestrator", "Ready", "Runs everything"],
            ["Planner", "Ready", "Planner, Trend Researcher, Helper (optional)"],
            ["Lawyers", "Later", "Legal Document Review"]])

    def test_missing_teams_file(self):
        (self.root / "docs/teams.md").unlink()
        self.add("shop")
        data = self.page()[1]
        self.assertTrue(data["teamsError"])
        self.assertNotIn("error", data["projects"][0])

    def test_order_and_twenty_projects(self):
        for n in range(20):
            self.add(f"p{n:02}", GOOD.replace("Active", build.STATES[n % 3]))
        states = [p["state"] for p in self.page()[1]["projects"]]
        self.assertEqual(states, ["Active"] * 7 + ["Paused"] * 7 + ["Finished"] * 6)

    def test_failed_write_keeps_old_page(self):
        self.out.write_text("old")
        with self.assertRaises(UnicodeEncodeError):
            build.write_safely(self.out, "\ud800")
        self.assertEqual(self.out.read_text(), "old")
        self.assertEqual(list(self.root.glob(".dashboard-*")), [])


if __name__ == "__main__":
    unittest.main()
