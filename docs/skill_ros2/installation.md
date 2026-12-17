# Local installation in Codex

From the root of `m3pro_ws`, initialize the submodule and create its environment with `uv`.

```bash
skill_dir=submodules/ros2-engineering-skills
git submodule update --init -- "$skill_dir"

uv venv --python 3.13 "$skill_dir/.venv"
uv pip install --python "$skill_dir/.venv/bin/python" \
  -r "$skill_dir/requirements.txt"

"$skill_dir/.venv/bin/python" "$skill_dir/scripts/install_skill.py" \
  --client codex --project "$PWD" --force

"$skill_dir/.venv/bin/python" "$skill_dir/scripts/install_skill.py" \
  --client codex --project "$PWD" --verify
```

The installer copies the skill to `.agents/skills/ros2-engineering-skills/`. Verification should return `"status": "clean"`.
