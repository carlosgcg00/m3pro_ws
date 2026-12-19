#!/usr/bin/env python3
"""Compare model behavior on isolated synthetic Codex workspaces."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile

ROOT = Path(__file__).resolve().parents[1]
SKILL = Path(".agents/skills/ros2-architecture-design-drawio")
RESOURCES = (
    "SKILL.md", "assets", "examples", "references", "schemas", "scripts", "tests/fixtures"
)
DESCRIPTION = re.compile(r"^description: .*?$", re.MULTILINE)


def install(source, destination, baseline):
    destination.mkdir(parents=True)
    if source == "worktree":
        for name in RESOURCES:
            origin = ROOT / name
            target = destination / name
            target.parent.mkdir(parents=True, exist_ok=True)
            if origin.is_dir():
                shutil.copytree(origin, target, ignore=shutil.ignore_patterns("__pycache__"))
            elif origin.is_file():
                shutil.copyfile(origin, target)
        return
    revision = baseline if source == "description-only" else source
    commit = subprocess.check_output(
        ["git", "rev-parse", "--verify", "--end-of-options", revision + "^{commit}"],
        cwd=ROOT, text=True,
    ).strip()
    archive = subprocess.check_output(["git", "archive", commit], cwd=ROOT)
    with tarfile.open(fileobj=BytesIO(archive)) as bundle:
        for member in bundle:
            path = Path(member.name)
            if not member.isfile() or not any(path == Path(name) or Path(name) in path.parents for name in RESOURCES):
                continue
            target = destination / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(bundle.extractfile(member).read())
    if source == "description-only":
        entry = destination / "SKILL.md"
        update = DESCRIPTION.search((ROOT / "SKILL.md").read_text()).group()
        entry.write_text(DESCRIPTION.sub(lambda match: update, entry.read_text(), count=1))


def observed_reads(trace):
    commands = []
    failed = []
    for line in trace.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if event.get("type") == "turn.failed":
            failed.append(event.get("error", {}).get("message", "turn failed"))
        item = event.get("item", {})
        command = item.get("command", "")
        if event.get("type") == "item.completed":
            exact_path = "ros2-architecture-design-drawio/SKILL.md" in command
            contents = item.get("aggregated_output") or ""
            read_skill_body = "name: ros2-architecture-design-drawio" in contents
            reads_file = re.search(r"\b(cat|sed|head|read_text|rg|awk|open)\b", command)
            if "SKILL.md" in command and reads_file and (read_skill_body or (exact_path and item.get("exit_code") == 0)):
                commands.append(command)
    return commands, failed


def digest(path):
    return sha256(path.read_bytes()).hexdigest() if path.is_file() else None


def run_case(args, variant, case):
    label, source = variant
    directory = args.output / label / case["id"]
    directory.mkdir(parents=True)
    workspace = directory / "workspace"
    install(source, workspace / SKILL, args.baseline)
    for target, origin in case.get("files", {}).items():
        path = workspace / target
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / origin, path)
    checks = case.get("changed", []) + case.get("protected", [])
    before = {name: digest(workspace / name) for name in checks}
    command = [
        args.codex, "exec", "--ephemeral", "--ignore-user-config", "--skip-git-repo-check",
        "--sandbox", "workspace-write", "--json", "--output-last-message", str(directory / "answer.md"),
    ]
    if args.model:
        command.extend(["--model", args.model])
    with (directory / "events.jsonl").open("w") as trace, (directory / "stderr.txt").open("w") as stderr:
        try:
            result = subprocess.run([*command, case["prompt"]], cwd=workspace, stdout=trace, stderr=stderr, timeout=args.timeout)
            exit_code = result.returncode
        except subprocess.TimeoutExpired:
            exit_code = 124
    trace = (directory / "events.jsonl").read_text(errors="replace")
    reads, failures = observed_reads(trace)
    pages = sorted(path for path in workspace.rglob("*.drawio") if workspace / ".agents" not in path.parents)
    output = workspace / case.get("output", "docs/architecture")
    errors = None
    validation_output = ""
    if pages and case["activate"]:
        verifier = subprocess.run(
            [sys.executable, "-B", str(ROOT / "scripts/validate_diagram.py"), *map(str, pages)],
            text=True, capture_output=True,
        )
        errors = bool(verifier.returncode)
        validation_output = verifier.stdout + verifier.stderr
    (directory / "validation.txt").write_text(validation_output)
    return {
        "variant": label, "case": case["id"], "exit_code": exit_code, "failures": failures,
        "expected_activation": case["activate"], "activation_observed": bool(reads) if exit_code == 0 else None,
        "read_commands": reads,
        "pages": [str(path.relative_to(workspace)) for path in pages],
        "page_count_matches": len(pages) == case["pages"] if exit_code == 0 else None,
        "output_path_matches": all(output in path.parents for path in pages) if exit_code == 0 else None,
        "readme_present": (output / "README.md").is_file() if case["activate"] else None,
        "diagram_errors": errors,
        "protected_unchanged": all(digest(workspace / name) == before[name] for name in case.get("protected", [])),
        "requested_files_changed": all(digest(workspace / name) not in {None, before[name]} for name in case.get("changed", [])),
        "manual_review": case["review"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", default="7564058", help="Git revision before this round of improvements")
    parser.add_argument("--variant", action="append", metavar="LABEL=REVISION", help="repeat to compare additional stages")
    parser.add_argument("--case", action="append", help="evaluate only the given case ID(s)")
    parser.add_argument("--output", required=True, type=Path, help="new directory for raw traces and results")
    parser.add_argument("--codex", default="codex")
    parser.add_argument("--model")
    parser.add_argument("--timeout", type=int, default=180)
    parser.add_argument("--jobs", type=int, default=2)
    args = parser.parse_args()
    args.codex = shutil.which(args.codex) or parser.error("Codex CLI is missing")
    args.output = args.output.resolve()
    cases = json.loads((ROOT / "evals/cases.json").read_text())
    known = {case["id"] for case in cases}
    if set(args.case or []) - known or args.jobs < 1 or args.timeout < 1:
        parser.error("unknown case or invalid job/timeout value")
    cases = [case for case in cases if not args.case or case["id"] in args.case]
    requested = args.variant or [f"baseline={args.baseline}", "description=description-only", "candidate=worktree"]
    variants = [tuple(value.split("=", 1)) for value in requested]
    if any(len(pair) != 2 or not re.fullmatch(r"[a-zA-Z0-9_-]+", pair[0]) or not pair[1] for pair in variants):
        parser.error("each variant needs a safe label and a Git revision, worktree or description-only")
    if len({pair[0] for pair in variants}) != len(variants) or args.output.exists():
        parser.error("variant labels must be unique and the output directory must be new")
    args.output.mkdir(parents=True)
    reports = []
    for variant in variants:
        with ThreadPoolExecutor(max_workers=args.jobs) as executor:
            for report in executor.map(lambda case: run_case(args, variant, case), cases):
                reports.append(report)
                print(report["variant"], report["case"], report["exit_code"], report["activation_observed"], flush=True)
        (args.output / "results.json").write_text(json.dumps(reports, indent=2) + "\n")
    return int(any(report["exit_code"] for report in reports))


if __name__ == "__main__":
    sys.exit(main())
