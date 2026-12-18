# ROS 2 Architecture Design with Draw.io in Codex

This workspace pins the [skill repository](https://github.com/carlosgcg00/ros2-architecture-design-drawio-skill) as a Git submodule and tracks its installed copy under `.agents/skills/ros2-architecture-design-drawio/`.

From the root of `m3pro_ws`, initialize the submodule and check that the installed skill is present.

```bash
git submodule update --init -- submodules/ros2-architecture-design-drawio-skill
test -r .agents/skills/ros2-architecture-design-drawio/SKILL.md
```

The submodule uses GitHub SSH. The tracked copy is ready to use after cloning `m3pro_ws`. To recreate a missing copy from the initialized submodule, run the following from the workspace root.

```bash
skill_src=submodules/ros2-architecture-design-drawio-skill
skill_dir=.agents/skills/ros2-architecture-design-drawio
mkdir -p "$skill_dir"
git -C "$skill_src" archive HEAD | tar -xf - -C "$skill_dir"
```

## Use in Codex

Open Codex from the workspace root and run `$ros2-architecture-design-drawio Design the ROS 2 architecture of this project.` The skill saves editable `.drawio` files and PNG previews in `docs/architecture/`. External images used by the diagrams go in `docs/figures/`. Output defaults to English unless another language is requested.

PNG export uses Python 3 and local Draw.io Desktop. The skill uses [ROS 2 Engineering Skills](../skill_ros2/installation.md) and [Draw.io](../skill_drawio/installation.md) when available. Both companion skills are optional. The generation and export workflow runs locally.
