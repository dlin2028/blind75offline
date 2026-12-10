"""Build and grade the local Blind 75 workspace."""

import argparse
import json
import os
import re
import signal
import sqlite3
import subprocess
import sys
import textwrap
import time
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from judge_memory import process_memory

ROOT = Path(__file__).resolve().parent
PRACTICE = ROOT / "practice"
DATABASE = ROOT / ".leetoffline" / "progress.sqlite3"
TIME_LIMIT = 5
MEMORY_LIMIT_MIB = 256
MEMORY_LIMIT = MEMORY_LIMIT_MIB * 1024**2
MEMORY_ERROR = f"Memory limit exceeded ({MEMORY_LIMIT_MIB} MiB)."


def load_catalog():
    problems = {}
    for path in sorted((ROOT / "catalog").glob("*.json")):
        for problem in json.loads(path.read_text(encoding="utf-8")):
            problem_id = problem["id"]
            if problem_id in problems:
                raise ValueError(f"Duplicate catalog ID: {problem_id}")
            problems[problem_id] = problem
    if len(problems) != 75:
        raise ValueError(f"Expected 75 problems, found {len(problems)}.")
    return problems


def solution_path(problem):
    slug = re.sub(r"[^a-z0-9]+", "-", problem["title"].lower()).strip("-")
    return PRACTICE / f"{problem['id']:04d}-{slug}.py"


def as_json(value):
    return json.dumps(value, ensure_ascii=False)


def solution_template(problem):
    description = problem["description"]
    parts = [f"{problem['id']}. {problem['title']}", problem["difficulty"] + " · " + problem["topic"]]
    for paragraph in description.split("\n\n"):
        parts.extend(["", textwrap.fill(paragraph, width=90)])
    parts.extend(["", "Constraints"])
    for constraint in problem["constraints"]:
        parts.append(textwrap.fill(constraint, width=90, initial_indent="- ", subsequent_indent="  "))
    for number, (arguments, expected) in enumerate(problem["cases"][:2], 1):
        label = "Accepted outputs" if problem.get("compare") == "any_of" else "Expected"
        parts.extend(["", f"Example {number}", f"Input arguments: {as_json(arguments)}",
                      f"{label}: {as_json(expected)}"])

    starter = problem["starter"].rstrip()
    imports = ["from __future__ import annotations"]
    if not re.search(r"^(?:from typing import|import typing)", starter, re.MULTILINE):
        imports.append("from typing import List, Optional")
    node_names = [name for name in ("ListNode", "TreeNode", "Node")
                  if re.search(rf"\b{name}\b", starter)]
    if node_names:
        imports.extend(["from typing import TYPE_CHECKING", "", "if TYPE_CHECKING:",
                        "    from judge import " + ", ".join(node_names)])
    header = "\n".join(f"# {line}".rstrip() for line in "\n".join(parts).splitlines())
    return header + "\n\n" + "\n".join(imports) + "\n\n\n" + starter + "\n"


def initialize(problems):
    PRACTICE.mkdir(exist_ok=True)
    lines = ["# Blind 75", "", "Open a Python file below. Run **Blind 75: Run Examples**",
             "or **Blind 75: Submit** with the solution file active.", ""]
    last_topic = None
    created = 0
    for problem in problems.values():
        path = solution_path(problem)
        try:
            with path.open("x", encoding="utf-8") as solution:
                solution.write(solution_template(problem))
            created += 1
        except FileExistsError:
            pass
        if problem["topic"] != last_topic:
            if last_topic is not None:
                lines.append("")
            last_topic = problem["topic"]
            lines.extend([f"## {last_topic}", ""])
        lines.append(f"- [{problem['id']}. {problem['title']}]({path.name}) · {problem['difficulty']}")
    (PRACTICE / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(problems)} problems ready in practice/README.md. Created {created} solution files.")


def resolve_problem(problems, target):
    if re.fullmatch(r"[0-9]{1,5}", target):
        if int(target) in problems:
            return problems[int(target)]
    else:
        path = Path(target).resolve()
        for problem in problems.values():
            if path == solution_path(problem).resolve():
                return problem
    raise ValueError("Open a generated practice .py file or supply its numeric problem ID.")


def accepted_problems(problem_id=None):
    DATABASE.parent.mkdir(exist_ok=True)
    with closing(sqlite3.connect(DATABASE)) as connection, connection:
        connection.execute("CREATE TABLE IF NOT EXISTS solved (problem_id INTEGER PRIMARY KEY)")
        if problem_id is not None:
            connection.execute("INSERT OR IGNORE INTO solved VALUES (?)", (problem_id,))
        return {row[0] for row in connection.execute("SELECT problem_id FROM solved")}


def show_progress(problems):
    solved = accepted_problems() if DATABASE.exists() else set()
    topics = {}
    for problem in problems.values():
        topics.setdefault(problem["topic"], []).append(problem)
    total = len(solved.intersection(problems))
    print(f"Blind 75 progress   {total}/{len(problems)} solved")
    for topic, members in topics.items():
        completed = [p for p in members if p["id"] in solved]
        print(f"  {topic:20} {len(completed):2}/{len(members):2}")
        for problem in completed:
            print(f"    {problem['id']:>4}. {problem['title']}")


def stop_worker(worker):
    if os.name == "posix":
        try:
            os.killpg(worker.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    else:
        worker.kill()
    worker.wait()


def wait_for_worker(worker):
    deadline = time.monotonic() + TIME_LIMIT
    try:
        while worker.poll() is None:
            if process_memory(worker.pid) > MEMORY_LIMIT:
                stop_worker(worker)
                return MEMORY_ERROR
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                stop_worker(worker)
                return f"Time limit exceeded ({TIME_LIMIT} seconds)."
            time.sleep(min(0.02, remaining))
    except KeyboardInterrupt:
        stop_worker(worker)
        raise
    return None


def judge(problem, source, examples_only):
    request = {
        "problem": problem,
        "source": str(source),
        "examples_only": examples_only,
        "memory_limit": MEMORY_LIMIT,
    }
    with TemporaryDirectory(prefix="leetoffline-") as folder:
        payload = Path(folder) / "input.json"
        result = Path(folder) / "result.json"
        payload.write_text(as_json(request), encoding="utf-8")
        command = [sys.executable, "-I", str(ROOT / "judge.py"), str(payload), str(result)]
        with subprocess.Popen(command, cwd=folder, stdin=subprocess.DEVNULL,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                              start_new_session=os.name == "posix") as worker:
            error = wait_for_worker(worker)
        if error:
            return {"error": error}
        if worker.returncode != 0 or not result.exists():
            return {"error": f"The Python process exited before grading completed (exit {worker.returncode})."}
        outcome = json.loads(result.read_text(encoding="utf-8"))
        if outcome.get("memory_exceeded"):
            return {"error": MEMORY_ERROR}
        return outcome


def grade(problem, examples_only):
    source = solution_path(problem)
    if not source.is_file():
        raise ValueError("Run the Blind 75: Initialize task to create your practice files.")
    verb = "Examples" if examples_only else "Submission"
    print(f"{verb} · {problem['id']}. {problem['title']}", flush=True)
    outcome = judge(problem, source, examples_only)
    if outcome.get("stdout"):
        print(outcome["stdout"].rstrip())
    if outcome.get("error"):
        print(outcome["error"])
        return 1

    passed = 0
    for number, case in enumerate(outcome["results"], 1):
        if case["passed"]:
            passed += 1
        if examples_only or not case["passed"] or case.get("stdout"):
            status = "PASS" if case["passed"] else "FAIL"
            print(f"  {status}  Case {number}")
        if not case["passed"]:
            print(f"        Input:    {case['input']}")
            print(f"        Expected: {case['expected']}")
            if case.get("error"):
                print(case["error"])
            else:
                print(f"        Got:      {case['actual']}")
        if case.get("stdout"):
            print(textwrap.indent(case["stdout"].rstrip(), "        "))
    count = len(outcome["results"])
    if passed != count:
        if examples_only:
            print(f"{passed}/{count} passed.")
        else:
            print(f"Submission stopped after case {count}.")
        return 1
    if examples_only:
        print(f"{passed}/{count} examples passed.")
    else:
        accepted_problems(problem["id"])
        print(f"Accepted. {passed}/{count} cases passed. Progress saved.")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init", help="Create the practice files and problem index")
    commands.add_parser("progress", help="Show solved problems by topic")
    commands.add_parser("run", help="Run the two examples for a problem").add_argument("problem")
    commands.add_parser("submit", help="Grade all tests and save accepted progress").add_argument("problem")
    args = parser.parse_args(argv)
    try:
        problems = load_catalog()
        if args.command == "init":
            initialize(problems)
        elif args.command == "progress":
            show_progress(problems)
        else:
            return grade(resolve_problem(problems, args.problem), args.command == "run")
    except (ValueError, OSError, sqlite3.Error) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("Run cancelled.", file=sys.stderr)
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
