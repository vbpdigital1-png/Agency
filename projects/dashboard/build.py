#!/usr/bin/env python3
"""Make dashboard.html from projects/*/STATUS.md and docs/teams.md.

Usage: python3 projects/dashboard/build.py [--root DIR] [--out FILE]
Needs only Python 3. The STATUS.md format is in projects/README.md.
"""
import argparse
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLACEHOLDER = "__DASHBOARD_DATA__"
PARTS = {"/*__PAGES_CSS__*/": "pages.css", "/*__PAGES_JS__*/": "pages.js"}
STAGES = ("Idea", "Research", "Plan", "Build", "Test", "Launch")
STATES = ("Active", "Paused", "Finished")
TEAM_STATUSES = ("Ready", "Next", "Later")
DATE = (r"[0-9]{4}-[0-9]{2}-[0-9]{2}", "%Y-%m-%d", "a date like 2026-12-23")
TIME = (DATE[0] + r" [0-9]{2}:[0-9]{2} UTC", "%Y-%m-%d %H:%M UTC",
        "a time like 2026-12-23 14:05 UTC")


class Bad(Exception):
    """The file breaks the format. The message is shown to the user."""


def check_when(value, kind, where):
    pattern, layout, example = kind
    try:
        if not re.fullmatch(pattern, value):
            raise ValueError
        datetime.strptime(value, layout)
    except ValueError:
        raise Bad(f"{where} needs {example}.") from None
    return value


def read_text(path):
    try:
        text = path.read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        raise Bad(f"{path.name} is missing.") from None
    except UnicodeDecodeError:
        raise Bad(f"{path.name} is not plain UTF-8 text.") from None
    except OSError:
        raise Bad(f"{path.name} could not be opened.") from None
    return text.replace("\r\n", "\n")


def parse_status(text, teams=None):
    """Return the project's details, or raise Bad. teams=None skips the team check."""
    lines = [(n, line.rstrip()) for n, line in enumerate(text.split("\n"), 1) if line.strip()]
    pos = 0

    def field(prefix, label):
        nonlocal pos
        if pos >= len(lines):
            raise Bad(f"The {label} line is missing.")
        n, line = lines[pos]
        if not line.startswith(prefix.rstrip()):
            raise Bad(f"Line {n} should be the {label} line, starting with \"{prefix.strip()}\".")
        value = line[len(prefix):].strip()
        if not value:
            raise Bad(f"The {label} line is empty.")
        if not line.startswith(prefix):
            raise Bad(f"Line {n} needs a space after \"{prefix.strip()}\".")
        if "|" in value:
            raise Bad(f"Line {n} has a | inside the text.")
        pos += 1
        return value

    def items(heading, kind, count):
        nonlocal pos
        if pos >= len(lines):
            raise Bad(f"The \"{heading}\" heading is missing.")
        n, line = lines[pos]
        if line != heading:
            raise Bad(f"Line {n} should be the heading \"{heading}\".")
        pos += 1
        found, none = [], False
        while pos < len(lines) and lines[pos][1].startswith("- "):
            n, line = lines[pos]
            pos += 1
            if line == "- none":
                none = True
                continue
            parts = [part.strip() for part in line[2:].split(" | ")]
            if len(parts) != count or not all(parts) or any("|" in part for part in parts):
                raise Bad(f"Line {n}, under \"{heading}\", needs exactly {count} parts "
                          "separated by \" | \".")
            check_when(parts[0], kind, f"Line {n}")
            if found and parts[0] > found[-1][0]:
                raise Bad(f"Line {n} is out of order. Items go newest first.")
            found.append(parts)
        if none and found:
            raise Bad(f"\"{heading}\" has both items and \"- none\".")
        if not none and not found:
            raise Bad(f"\"{heading}\" is empty. It should say \"- none\".")
        return found

    project = {"name": field("# ", "project name"), "stage": field("Stage: ", "Stage")}
    if project["stage"] not in STAGES:
        raise Bad(f"Stage must be one of: {', '.join(STAGES)}.")
    project["state"] = field("State: ", "State")
    if project["state"] not in STATES:
        raise Bad(f"State must be one of: {', '.join(STATES)}.")
    project["updated"] = check_when(field("Updated: ", "Updated"), TIME, "The Updated line")
    following = field("Next: ", "Next")
    project["next"] = "" if following == "none" else following
    project["working"] = items("Working:", TIME, 4)
    for _, team, agent, _ in project["working"]:
        if teams is not None and team not in teams:
            raise Bad(f"The team \"{team}\" is not in docs/teams.md.")
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", agent):
            raise Bad(f"\"{agent}\" is not an agent file name.")
    project["needs"] = items("Needs you:", DATE, 2)
    project["done"] = items("Done:", DATE, 2)
    if pos < len(lines):
        raise Bad(f"Line {lines[pos][0]} is not part of the format.")
    return project


def plain(cell):
    """Remove markdown marks, the star and "(new)" from a table cell."""
    cell = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", cell)
    cell = re.sub(r"\(new\)", "", cell, flags=re.I)
    cell = re.sub(r"[*`★]", "", cell)
    return re.sub(r"\s+", " ", cell).replace(" ,", ",").strip()


def parse_teams(text):
    """Return (teams, problem). Good rows are kept if another row is wrong."""
    teams, problems, inside = [], [], False
    for n, line in enumerate(text.split("\n"), 1):
        line = line.strip()
        if not line.startswith("|"):
            if inside:
                break
            continue
        cells = [plain(cell) for cell in line.strip("|").split("|")]
        if not inside:
            inside = cells == ["Team", "Status", "Agents"]
        elif all(re.fullmatch(r":?-+:?", cell) for cell in cells):
            continue
        elif len(cells) != 3 or not all(cells) or cells[1] not in TEAM_STATUSES:
            problems.append(f"Line {n} of docs/teams.md needs a team, then Ready, Next or Later, "
                            "then its agents.")
        else:
            if cells[2] == "CLAUDE.md":
                cells[2] = "Runs everything"  # wording from the approved design
            teams.append(cells)
    if not teams and not problems:
        problems.append("docs/teams.md has no table with the columns Team, Status and Agents.")
    return teams, " ".join(problems)


def list_files(folder):
    try:
        return sorted((f.name for f in folder.iterdir()
                       if f.is_file() and not f.is_symlink()
                       and not f.name.startswith(".") and f.name != "dashboard.html"),
                      key=str.lower)
    except OSError:
        return []


def collect(root, now=None):
    try:
        teams, problem = parse_teams(read_text(root / "docs" / "teams.md"))
    except Bad as error:
        teams, problem = [], str(error)
    # With a faulty teams list, a team name cannot be fairly called wrong.
    names = None if problem else {team[0] for team in teams}
    base = root / "projects"
    folders = sorted(f for f in base.iterdir() if f.is_dir()) if base.is_dir() else []
    projects = []
    for folder in folders:
        if folder.name.startswith(".") or folder.name == "__pycache__":
            continue
        try:
            project = parse_status(read_text(folder / "STATUS.md"), names)
        except Bad as error:
            project = {"name": folder.name, "error": str(error),
                       "working": [], "needs": [], "done": []}
        project["files"] = list_files(folder)
        projects.append(project)
    # Unreadable first, then Active, Paused, Finished; newest update first in each.
    projects.sort(key=lambda p: p.get("updated", ""), reverse=True)
    projects.sort(key=lambda p: -1 if "error" in p else STATES.index(p["state"]))
    now = now or datetime.now(timezone.utc)
    return {"made": now.strftime("%Y-%m-%d %H:%M UTC"), "projects": projects,
            "teams": teams, "teamsError": problem}


def render(data):
    template = (HERE / "template.html").read_text(encoding="utf-8")
    for mark, name in PARTS.items():
        part = (HERE / name).read_text(encoding="utf-8")
        if template.count(mark) != 1 or re.search(r"</(script|style)", part, re.I):
            raise SystemExit(f"{name} cannot be placed in template.html.")
        template = template.replace(mark, part)
    if template.count(PLACEHOLDER) != 1:
        raise SystemExit("template.html must contain the data placeholder exactly once.")
    return template.replace(PLACEHOLDER, json.dumps(data).replace("<", "\\u003c"))


def write_safely(path, text):
    """Write a temporary file, then swap it in, so a failed build keeps the old page."""
    handle, temporary = tempfile.mkstemp(dir=path.parent, prefix=".dashboard-")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as file:
            file.write(text)
        os.chmod(temporary, 0o644)
        os.replace(temporary, path)
    except BaseException:
        os.unlink(temporary)
        raise


def main(argv=None):
    parser = argparse.ArgumentParser(description="Make the dashboard page.")
    parser.add_argument("--root", type=Path, default=HERE.parent.parent,
                        help="folder holding projects/ and docs/")
    parser.add_argument("--out", type=Path, help="page to write")
    args = parser.parse_args(argv)
    if not args.root.is_dir():
        parser.error(f"{args.root} is not a folder")
    out = args.out or args.root / "projects" / "dashboard" / "dashboard.html"
    if not out.parent.is_dir():
        parser.error(f"{out.parent} does not exist; choose a file with --out")
    data = collect(args.root)
    write_safely(out, render(data))
    print(f"Made {out} with {len(data['projects'])} project(s) and {len(data['teams'])} teams.")
    for project in data["projects"]:
        if "error" in project:
            print(f"Cannot read {ascii(project['name'])}: {ascii(project['error'])}",
                  file=sys.stderr)
    if data["teamsError"]:
        print(data["teamsError"], file=sys.stderr)


if __name__ == "__main__":
    main()
