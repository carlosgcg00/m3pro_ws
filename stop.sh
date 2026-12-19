#!/usr/bin/env bash
# Stop the ROS 2 launch processes belonging to this M3 Pro checkout.
set -euo pipefail

repo_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
exec /usr/bin/python3 - "$repo_dir" "$@" <<'PY'
import argparse
from dataclasses import dataclass
import os
from pathlib import Path
import shlex
import signal
import time


@dataclass
class Process:
    parent: int
    start: str
    name: str
    tagged: bool
    launcher: bool
    legacy_gazebo: bool


LAUNCH_FILES = {
    ("m3pro_bringup", "bringup.launch.py"),
    ("m3pro_bringup", "demo_room.launch.xml"),
    ("m3pro_bringup", "depot.launch.py"),
    ("m3pro_bringup", "warehouse.launch.xml"),
    ("m3pro_bringup", "house.launch.py"),
    ("m3pro_gazebo", "simulation.launch.py"),
    ("m3pro_moveit", "arm.launch.py"),
}


def in_checkout(value, root):
    path = Path(value)
    return path.is_absolute() and path.resolve().is_relative_to(root)


def owns_named_launch(args, env, root):
    if len(args) < 3 or args[0] != "launch" or tuple(args[1:3]) not in LAUNCH_FILES:
        return False
    for prefix in env.get("AMENT_PREFIX_PATH", "").split(os.pathsep):
        if prefix and (Path(prefix) / "share/ament_index/resource_index/packages" / args[1]).is_file():
            return in_checkout(prefix, root)
    return False


def inspect_process(path, root):
    try:
        if path.stat().st_uid != os.getuid():
            return None
        name, _, state = (path / "stat").read_text().rpartition(")")
        fields = state.split()
        if fields[0] == "Z":
            return None
        argv = os.fsdecode((path / "cmdline").read_bytes()).rstrip("\0").split("\0")
        env = dict(item.split("=", 1) for item in os.fsdecode((path / "environ").read_bytes()).split("\0")
                   if "=" in item)
        tagged = in_checkout(env.get("M3PRO_INSTALL_PREFIX", ""), root)
        ros_cli = argv[:2] if Path(argv[0]).name.startswith("python") else argv[:1]
        args = argv[len(ros_cli):]
        if Path(ros_cli[-1]).name != "ros2":
            args = []
        launcher = owns_named_launch(args, env, root) or (
            len(args) >= 2 and args[0] == "launch" and in_checkout(args[1], root)
            and Path(args[1]).name in {filename for _, filename in LAUNCH_FILES}
        )
        # Older Gazebo children can still be attributed if their exact world is installed here.
        command = shlex.split(argv[0]) if argv[0].startswith("gz sim ") else argv
        is_gazebo = len(command) >= 2 and Path(command[0]).name == "gz" and command[1] == "sim"
        legacy_gazebo = is_gazebo and any(
            in_checkout(arg, root)
            and arg.endswith(".sdf")
            and ("share/m3pro_gazebo/worlds/" in arg or "src/m3pro_gazebo/worlds/" in arg)
            for arg in command[2:]
        )
        return Process(int(fields[1]), fields[19], name.split("(", 1)[1], tagged, launcher, legacy_gazebo)
    except (OSError, ValueError, IndexError, RuntimeError):
        return None


def owned_processes(root):
    processes = {}
    for entry in Path("/proc").iterdir():
        if entry.name.isdecimal() and (process := inspect_process(entry, root)) is not None:
            processes[int(entry.name)] = process

    excluded = {os.getpid()}
    parent = os.getppid()
    while parent in processes and parent not in excluded:
        excluded.add(parent)
        parent = processes[parent].parent

    owned = {
        pid: process for pid, process in processes.items() if pid not in excluded
        and (process.tagged or process.launcher or process.legacy_gazebo)
    }
    while True:
        children = {
            pid: process for pid, process in processes.items()
            if pid not in owned and pid not in excluded and process.parent in owned
        }
        if not children:
            return owned
        owned.update(children)


def notify(processes, sig, root):
    for pid, process in processes.items():
        try:
            fd = os.pidfd_open(pid)
        except ProcessLookupError:
            continue
        try:
            current = inspect_process(Path("/proc") / str(pid), root)
            if current is not None and current.start == process.start:
                signal.pidfd_send_signal(fd, sig)
        except ProcessLookupError:
            pass
        finally:
            os.close(fd)


def wait_for_exit(root, seconds):
    deadline = time.monotonic() + seconds
    while (remaining := owned_processes(root)) and time.monotonic() < deadline:
        time.sleep(0.25)
    return remaining


def main():
    parser = argparse.ArgumentParser(
        prog="stop.sh", description="Stop this checkout's Gazebo, Nav2, RViz, and MoveIt processes.",
    )
    parser.add_argument("checkout", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--dry-run", action="store_true", help="List matching processes without sending signals.")
    args = parser.parse_args()
    owned = owned_processes(args.checkout)
    if not owned:
        print("No M3 Pro processes found for this checkout.")
        return 0
    for pid, process in sorted(owned.items()):
        print(f"{'Would stop' if args.dry_run else 'Stopping'} {pid} {process.name}", flush=True)
    if args.dry_run:
        return 0

    launchers = {pid: process for pid, process in owned.items() if process.launcher}
    notify(launchers or owned, signal.SIGINT, args.checkout)
    remaining = wait_for_exit(args.checkout, 6)
    if remaining:
        notify(remaining, signal.SIGTERM, args.checkout)
        remaining = wait_for_exit(args.checkout, 4)
    if remaining:
        notify(remaining, signal.SIGKILL, args.checkout)
        remaining = wait_for_exit(args.checkout, 2)
    if remaining:
        print("Still running:", ", ".join(str(pid) for pid in sorted(remaining)))
        return 1
    print("M3 Pro processes stopped.")
    return 0


raise SystemExit(main())
PY
