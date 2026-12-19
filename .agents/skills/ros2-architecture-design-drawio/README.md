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

**PNG export.** Use Python 3.9+ and a local copy of Draw.io Desktop. The exporter renders PNGs locally and embeds the editable diagrams. See [Regenerate PNG previews](#regenerate-png-previews) for how to point the exporter to your installation.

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

> $ros2-architecture-design-drawio Document this ROS 2 workspace at L0–L3. Use standard depth and identify the relevant launch profiles.

Other requests might ask for an as-is subsystem overview, a proposed architecture from requirements, an L3 communication diagram for one launch, or an update to only deployment and TF.

| Depth | Scope |
| --- | --- |
| overview | Context, responsibilities and a relevant detail |
| standard | Main evidence-backed views of the system, selected per project |
| detailed | Further subsystem, interface or implementation refinement |
| custom | The requested levels, viewpoints, subsystem and launch profiles |

Levels range from L0 system context through L1 subsystems, L2 components, L3 interfaces and interactions, and L4 implementation. Use the [view catalog](references/viewpoints.md) to choose which question each diagram answers. Depth and launch profile are independent choices.

| Target location | Content |
| --- | --- |
| `docs/architecture/` | Single-page editable .drawio files, matched PNG previews, and a source-linked diagram index |
| `docs/architecture/architecture.json` | Optional shared [architecture model](references/architecture-model.md) for multi-view projects |
| `docs/figures/` | External assets actually used, with provenance |

Override the architecture output directory in the prompt, for example `design/ros2/`. The skill writes the index there and records the actual path and evidence mode. See the [degraded modes](references/architecture.md#evidence-when-inputs-are-limited).

Copy the [viewpoint template](references/viewpoints.md), consult its matching [worked example](examples/README.md), and replace its guides with project content. The [design tokens](assets/design-tokens.yaml) and [shape library](assets/ros2-shape-library.xml) support a consistent native appearance. To customize a theme, update tokens and styled samples together while preserving category, boundary and connector meanings. Follow the [visual system](references/visual-design-system.md).

## Validate and update

Use Python 3.9+ and the local validators. Both validators use the Python standard library.

```bash
skill=.agents/skills/ros2-architecture-design-drawio
output=docs/architecture
python3 "$skill/scripts/validate_architecture.py" "$output/architecture.json"
python3 "$skill/scripts/validate_diagram.py" "$output" --model "$output/architecture.json"
```

For a single lightweight view, run diagram validation without the model option. See [validation](references/validation.md) for checks, PNG status and repository tests. The [software-only fixture](tests/fixtures/software_only/architecture.json) pairs a generic model with an [editable communication view](tests/fixtures/software_only/01-L3-ROS-communication.drawio).

For incremental updates, preserve stable IDs and linked filenames. Review changed evidence, model records and dependent views, then edit and re-export those views. Carry over manual geometry where applicable. See the [update workflow](references/architecture-model.md#update-a-view).

## Regenerate PNG previews

The exporter uses Python 3 and Draw.io Desktop. Pass the chosen output directory when it differs from docs/architecture/. Pass the diagram files explicitly or give an output directory containing single-page `.drawio` files. Run it from the target project root.

```bash
python3 .agents/skills/ros2-architecture-design-drawio/scripts/export_png.py docs/architecture
```

If Draw.io Desktop is outside `PATH`, provide `--drawio /path/to/drawio` or set `DRAWIO_BIN`. WSL can use the Windows executable when its path is supplied. Draw.io Desktop embeds the original diagram in each PNG. [Draw.io Desktop releases](https://github.com/jgraph/drawio-desktop/releases)

## Evaluate the skill in Codex

Use the [bilingual evaluation suite](evals/README.md) to compare skill activation and delivered artifacts on the same synthetic prompts.
