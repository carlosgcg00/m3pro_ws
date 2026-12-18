# ROS 2 Architecture Design with Draw.io

A standalone Codex skill for designing or documenting the architecture of a ROS 2 project. It uses the project under review for evidence and can document a proposed system from requirements. The skill and its output default to English. Users can explicitly request another language.

## Install in a project

Clone this skill repository or extract its release archive. Place the full skill folder at `.agents/skills/ros2-architecture-design-drawio/` in your target project. Its `SKILL.md` should be directly inside that folder.

To keep the skill as a Git submodule, run the following in the target project with `SKILL_REPO_URL` set to the URL or path of this Git repository.

```bash
git submodule add "$SKILL_REPO_URL" .agents/skills/ros2-architecture-design-drawio
```

In a fresh clone of the target project, run `git submodule update --init -- .agents/skills/ros2-architecture-design-drawio`. Open Codex from the target project's root. [Codex skill discovery](https://developers.openai.com/codex/skills)

## Requirements and recommended skills

**Required for the full `.drawio` and `.png` deliverable.** Install Python 3 and a local copy of Draw.io Desktop. The exporter renders PNGs locally and embeds the editable diagrams. See [Regenerate PNG previews](#regenerate-png-previews) for how to point the exporter to your installation.

**For the best results, install both companion skills.** Install them in the target project using the commands below. When available, the architecture skill uses their guidance in this order.

1. `ros2-engineering-skills` helps interpret launch files, nodes, interfaces, QoS, and TF before drawing. [ROS 2 Engineering Skills](https://github.com/dbwls99706/ros2-engineering-skills)
2. `drawio` guides native Draw.io authoring, layout, and local export. [Official Draw.io skill](https://github.com/jgraph/drawio-mcp/tree/main/plugins/codex/drawio/skills/drawio)

Both companion skills are optional. The bundled references cover the workflow when either is unavailable. The project generates and exports its files locally, so the hosted Draw.io MCP server is optional. When local PNG export is unavailable, the workflow can still deliver editable `.drawio` files.

## Download and install the companion skills

Run these commands from the root of the ROS 2 project you want to document. Use `git submodule add` when adding a dependency for the first time. If the submodules are already declared, run `git submodule update --init -- submodules/ros2-engineering-skills submodules/drawio-mcp` to fetch both pinned revisions and continue with the local installation steps.

### ROS 2 Engineering Skills

Download [dbwls99706/ros2-engineering-skills](https://github.com/dbwls99706/ros2-engineering-skills) and run its project-local installer in a Python virtual environment.

```bash
git submodule add https://github.com/dbwls99706/ros2-engineering-skills.git submodules/ros2-engineering-skills

ros2_skill=submodules/ros2-engineering-skills
python3 -m venv "$ros2_skill/.venv"
"$ros2_skill/.venv/bin/python" -m pip install -r "$ros2_skill/requirements.txt"
"$ros2_skill/.venv/bin/python" "$ros2_skill/scripts/install_skill.py" --client codex --project "$PWD"
```

The installer places the skill in `.agents/skills/ros2-engineering-skills/`.

### Draw.io skill

Download [jgraph/drawio-mcp](https://github.com/jgraph/drawio-mcp) and copy its complete Codex skill folder, including its helper scripts.

```bash
git submodule add https://github.com/jgraph/drawio-mcp.git submodules/drawio-mcp

drawio_skill=submodules/drawio-mcp/plugins/codex/drawio/skills/drawio
mkdir -p .agents/skills/drawio
cp -RL "$drawio_skill/." .agents/skills/drawio/
```

Open a new Codex session from the target project's root. The two skills appear as `$ros2-engineering-skills` and `$drawio`. Install [Draw.io Desktop](https://github.com/jgraph/drawio-desktop/releases) separately to enable local PNG export.

## Use

> $ros2-architecture-design-drawio Design the ROS 2 architecture of this project.

| Target location | Content |
| --- | --- |
| `docs/architecture/` | Editable `.drawio` files, matching `.png` previews with visual legends, and a source-linked diagram index |
| `docs/figures/` | External logos, illustrations or component images used by the diagrams, with attribution |

## Regenerate PNG previews

The exporter uses Python 3 and Draw.io Desktop. Pass the diagram files explicitly or give an output directory containing single-page `.drawio` files. Run it from the target project root.

```bash
python3 .agents/skills/ros2-architecture-design-drawio/scripts/export_png.py docs/architecture
```

If Draw.io Desktop is outside `PATH`, provide `--drawio /path/to/drawio` or set `DRAWIO_BIN`. WSL can use the Windows executable when its path is supplied. Draw.io Desktop embeds the original diagram in each PNG. [Draw.io Desktop releases](https://github.com/jgraph/drawio-desktop/releases)
