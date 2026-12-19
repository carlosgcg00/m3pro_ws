# Evaluate Codex skill behavior

The ten [cases](cases.json) include seven ROS 2 architecture requests and three exclusions in Spanish and English. The prompts use synthetic inputs and never name the skill. Cases cover software-only fan-out, multi-robot namespacing, updating a saved diagram, TF only, simulation with a custom path, incompatible QoS and a requirements-only proposal. The exclusions cover generic diagrams, ROS 1 only and code only.

Run from this repository with an authenticated Codex CLI:

```bash
python3 -B evals/run.py --output /tmp/ros2-skill-eval
```

The default comparison uses the original revision, the same revision with only the new description, and the current tree. The first comparison isolates triggering language and the second covers the workflow and resource changes. Use repeatable --variant arguments such as `--variant previous=HEAD --variant current=worktree` to compare each subsequent edit against its predecessor. Use --case for a targeted rerun. Set --model to keep the same model across all variants. Use a fresh output directory for each rerun.

Each isolated session installs only the matching project skill and receives identical synthetic input across variants. The runner records the CLI exit status, successful commands reading the skill entrypoint, expected file count and location, preserved files, and XML validator output. A successful entrypoint read is evidence of activation. In traces without that event, review the trace and answer before scoring the activation as missed. An execution failure is a missing observation.

Review each produced diagram against the case checklist. Compare scope, evidence, labels, endpoint semantics, readability and exact legend. Open complex diagrams at native and publication size before grading legibility. The unchanged-file check is byte-for-byte; also inspect the edited diagram's IDs and geometry in the update case. Record per-stage true/false activations, missed activations and rubric outcomes from completed runs. The validators alone cannot score diagram quality or model activation.

See the [measured comparison](results.md) for the initial three variants and the focused retest.
