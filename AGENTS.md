# Repository Guidelines

## Change Approval Policy

- Before modifying any file, explain what you intend to change and why.
- List the files that will be affected.
- Show a proposed diff whenever possible.
- Wait for my explicit approval before applying any changes.
- Request new approval if the scope of the changes expands.
- You may read files and analyze code without asking for permission.
- Do not commit or push changes without my explicit authorization.

## Project Structure

This workspace simulates the Yahboom ROSMASTER M3 Pro on Ubuntu 24.04 with ROS 2 Jazzy and Gazebo Harmonic. The four `ament_cmake` packages live under `src/`.

- `m3pro_description` provides the URDF, meshes, and Python helpers for the robot description.
- `m3pro_gazebo` contains simulation launchers, worlds, bridge and controller configuration, and the `manipulate` command.
- `m3pro_bringup` integrates Nav2, SLAM Toolbox, and RViz. It contains world launchers and the bundled demo map.
- `m3pro_moveit` contains MoveIt 2 launch and planning configuration for the arm.

See `examples/depot/` for the cube pickup demo and `docs/architecture/` for editable Draw.io diagrams. Keep generated `build/`, `install/`, and `log/` directories out of commits. `submodules/` contains contributor tooling with its own tests.

## Build and Run

Install the prerequisites in `README.md`, then run from the repository root.

```bash
source /opt/ros/jazzy/setup.bash
rosdep check --from-paths src --ignore-src --rosdistro jazzy
colcon build --base-paths src --symlink-install --cmake-args -DPython3_EXECUTABLE=/usr/bin/python3
source install/local_setup.bash
ros2 launch m3pro_bringup bringup.launch.py gui:=false rviz:=false
```

`rosdep check` verifies manifest dependencies. `colcon build` builds the four packages, and the launch starts Gazebo and Nav2 headless. Add `slam:=true` to generate a map with SLAM Toolbox.

## Coding Style and Naming

Use four spaces and `snake_case` in Python. Use two spaces for YAML and launch XML. Follow `m3pro_*` for package names and `<purpose>.launch.py` or `<purpose>.launch.xml` for launchers. Resolve installed assets through the ROS package index. Add new dependencies to `package.xml` and install new assets through the owning package's `CMakeLists.txt`. The workspace has no configured formatter or linter.

## Testing

The simulation packages have no automated test suite or coverage threshold. Follow `docs/rosmaster-m3-pro/verificacion.md` for runtime checks. Start the affected launcher, check `ros2 control list_controllers`, and confirm `/scan` publishes. For navigation changes, complete a Nav2 goal. For manipulation changes, execute an arm or gripper motion.

## Commits and Pull Requests

Use short, descriptive subjects. Recent history includes plain subjects and `feat:` prefixes. In pull requests, summarize the affected packages and behavior, list the launch commands and observed results, and link related issues when available. Include a Gazebo or RViz screenshot for visible changes.
