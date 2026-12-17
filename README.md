# ROSMASTER M3 Pro on ROS 2 Jazzy

Standalone simulation of the **Yahboom ROSMASTER M3 Pro** on Ubuntu 24.04, ROS 2 Jazzy, and Gazebo Harmonic. It includes a Mecanum base, Nav2, a demo world and map, RViz 2, arm and gripper control, and optional MoveIt 2 planning for the arm.

Yahboom publishes its ROS 2 Humble documentation for the physical robot in the [official ROSMASTER M3 Pro repository](https://github.com/YahboomTechnology/ROSMASTER-M3PRO). See the [Yahboom Technology GitHub profile](https://github.com/YahboomTechnology) for the manufacturer's other projects.

## Install

Start with [ROS 2 Jazzy Desktop on Ubuntu 24.04](https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html). WSL2 uses WSLg for the graphical windows. Run these commands from the repository root:

```bash
source /opt/ros/jazzy/setup.bash
sudo apt install python3-colcon-common-extensions python3-rosdep
# Run only if rosdep has never been initialized on this machine.
sudo rosdep init
rosdep update
rosdep install --from-paths src --ignore-src --rosdistro jazzy -y
colcon build --base-paths src --symlink-install --cmake-args -DPython3_EXECUTABLE=/usr/bin/python3
source install/local_setup.bash
```

The repository includes the URDF, meshes, world and map. The package manifests list the ROS dependencies for `rosdep`.

## Run with Docker

From the repository root, build the image and start Gazebo and Nav2 in headless mode:

```bash
docker build -t m3pro:jazzy .
docker run --rm --init -it --name m3pro m3pro:jazzy
```

In a second terminal, move the simulated arm and gripper:

```bash
docker exec m3pro m3pro-entrypoint ros2 run m3pro_gazebo manipulate demo
```

The image includes the workspace and its dependencies. See the [Docker usage guide](docs/uso.md#docker) for WSLg windows, inspection commands, and shutdown.

## Run

```bash
ros2 launch m3pro_bringup bringup.launch.py
```

In RViz, select **Nav2 Goal** and choose a free pose inside the room. The robot spawns at `(0, 0)`, which is also the initial AMCL pose for the demo map. Use **2D Pose Estimate** to reset the localization estimate.

In a second terminal, source Jazzy and the workspace and command the arm and gripper:

```bash
source /opt/ros/jazzy/setup.bash
source install/local_setup.bash
ros2 run m3pro_gazebo manipulate flex
ros2 run m3pro_gazebo manipulate open
ros2 run m3pro_gazebo manipulate close
```

Use `manipulate demo` to run all three steps or `manipulate straighten` to return the shoulder and elbow to zero. The terminal prints the outcome once the controller finishes each movement.

With the simulation running, launch the optional MoveIt RViz window:

```bash
ros2 launch m3pro_moveit arm.launch.py
```

In **MotionPlanning**, choose the `arm` group and the `flexionado` goal state. **Plan** previews the trajectory, and **Execute** sends it to the simulated controller. [See the usage guide for maps, RViz profiles, and arm commands](docs/uso.md).

Run `./stop.sh --dry-run` to see which processes belong to this checkout. Run `./stop.sh` to stop them. [Stopping the simulation](docs/uso.md#stop-the-simulation)

## Packages and documentation

| Package | Contents |
| --- | --- |
| `m3pro_description` | URDF, meshes, and model generation for ROS 2 and Gazebo |
| `m3pro_gazebo` | Demo world, LiDAR, bridge, arm and gripper controllers, and motion CLI |
| `m3pro_bringup` | Nav2, AMCL, SLAM, RViz configuration, and occupancy map |
| `m3pro_moveit` | Arm group, named poses, kinematics, OMPL, and MoveIt RViz profile |

- [Robot specifications and adaptation from Humble to Jazzy](docs/migracion-jazzy.md)
- [Usage and integration into another workspace](docs/uso.md)
- [Resources for the M3 Pro and this simulation](resources.md)
- [Sources, downloads, and licenses](docs/fuentes.md)
- [Verification and known limitations](docs/verificacion.md)
