# ROSMASTER M3 Pro on ROS 2 Jazzy

Standalone simulation of the **Yahboom ROSMASTER M3 Pro** on Ubuntu 24.04, ROS 2 Jazzy, and Gazebo Harmonic. It includes a Mecanum base, Nav2, a demo world and map, RViz 2, arm and gripper control, and optional MoveIt 2 planning for the arm.

Yahboom publishes its ROS 2 Humble documentation for the physical robot in the [official ROSMASTER M3 Pro repository](https://github.com/YahboomTechnology/ROSMASTER-M3PRO). See the [Yahboom Technology GitHub profile](https://github.com/YahboomTechnology) for the manufacturer's other projects.

## Repository structure

```text
m3pro_ws/
├── src/                                # ROS 2 packages built with colcon
│   ├── m3pro_description/              # Robot model
│   │   ├── urdf/                       # M3Pro.urdf
│   │   ├── meshes/                     # Robot geometry
│   │   └── m3pro_description/          # Python helpers for the robot description
│   ├── m3pro_gazebo/                   # Gazebo simulation
│   │   ├── launch/                     # Standalone simulation launcher
│   │   ├── config/                     # ROS–Gazebo bridge and ros2_control controllers
│   │   ├── worlds/                     # Demo room, Depot, Warehouse, and House
│   │   └── scripts/                    # Arm and gripper CLI and Depot world setup
│   ├── m3pro_bringup/                  # Navigation and mapping with Gazebo
│   │   ├── launch/                     # Main bringup and per-world launchers
│   │   ├── config/                     # Nav2 and AMCL parameters
│   │   ├── maps/                       # Bundled demo room occupancy map
│   │   └── rviz/                       # Navigation and sensor displays
│   └── m3pro_moveit/                   # MoveIt 2 planning for the arm
│       ├── launch/                     # Arm planning launcher
│       └── config/                     # Planning group, named poses, kinematics, and RViz
├── docs/
│   ├── architecture/                   # Editable Draw.io diagrams and PNG previews
│   ├── rosmaster-m3-pro/               # Robot, interfaces, usage, and verification guides
│   ├── skill_drawio/                   # Draw.io setup for Codex
│   ├── skill_ros2/                     # ROS 2 engineering skill setup and usage
│   └── skill_ros2_architecture/        # ROS 2 architecture diagram skill setup
├── examples/
│   └── depot/                          # Cube pickup demo and Gazebo models
├── docker/
│   └── entrypoint.sh                   # Container startup script
├── Dockerfile                          # Simulation image
├── stop.sh                             # Stops simulation processes from this checkout
├── resources.md                        # External references
├── submodules/                         # Draw.io and ROS 2 contributor tooling
├── .agents/skills/                     # Project skills for Codex
└── .codex/config.toml                  # Project configuration for Codex
```

`colcon build` generates `./build/`, `./install/`, and `./log/` in the workspace root.

## Features and where they come from

- **Robot model.** The workspace reuses the Yahboom URDF and STL meshes from a pinned revision of `dimwael/yahboom_m3pro_description`. At launch, the model code uses the URDF to generate the Gazebo SDF and adds the simulation plugins and sensors. [Source inventory](./docs/rosmaster-m3-pro/sources.md#inventory) · [Model code](./src/m3pro_description/m3pro_description/model.py)
- **Mecanum drive and sensors.** Gazebo Harmonic's `MecanumDrive` plugin lets the base move sideways, diagonally, and rotate in place. The ROS–Gazebo bridge forwards `/cmd_vel` to the base and brings back odometry, scans from a simulated central LiDAR, and color and depth images from the wrist camera. [Robot and simulation details](./docs/rosmaster-m3-pro/robot.md) · [Bridge configuration](./src/m3pro_gazebo/config/bridge.yaml)
- **Navigation and mapping.** The repository adapts upstream `nav2_bringup` parameters for the omnidirectional base. By default, AMCL localizes the robot on a saved occupancy map. With `slam:=true`, SLAM Toolbox builds a new map from the LiDAR scans while the robot explores. [Bringup launcher](./src/m3pro_bringup/launch/bringup.launch.py) · [Nav2 configuration](./src/m3pro_bringup/config/nav2.yaml)
- **Arm and gripper.** Gazebo exposes separate arm and gripper trajectory controllers through `gz_ros2_control`. The `manipulate` command sends preset motions to these controllers. MoveIt 2 adds arm trajectory planning and uses the same arm controller to execute its plans. [Controller configuration](./src/m3pro_gazebo/config/controllers.yaml) · [MoveIt configuration](./src/m3pro_moveit/config/moveit.yaml)
- **Worlds and maps.** The demo room and its map were created for this workspace. Depot and Warehouse reuse world definitions from `nav2_minimal_tb4_sim` and matching maps from `nav2_bringup`, with scene assets retrieved from Gazebo Fuel. House adapts the ROBOTIS TurtleBot3 world and starts SLAM Toolbox to build its map. The Depot pickup demo adds a cube and stand defined in this repository. [World credits](./src/m3pro_gazebo/worlds/THIRD_PARTY_NOTICES.md) · [Depot example](./examples/depot/)

## Install

### Install ROS 2 Jazzy Desktop

Follow these steps on Ubuntu 24.04 if Jazzy is not installed yet. Use a UTF-8 locale and the Ubuntu Universe repository. On WSL2, Gazebo and RViz use WSLg for their windows. [Official Jazzy installation guide](https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html)

```bash
sudo apt update
sudo apt install curl software-properties-common
sudo add-apt-repository universe

ros_apt_release="$(curl -fsSL -o /dev/null -w '%{url_effective}' \
  https://github.com/ros-infrastructure/ros-apt-source/releases/latest)"
ros_apt_version="${ros_apt_release##*/}"
ros_apt_deb="$(mktemp --suffix=.deb)"
curl -fL -o "$ros_apt_deb" \
  "https://github.com/ros-infrastructure/ros-apt-source/releases/download/${ros_apt_version}/ros2-apt-source_${ros_apt_version}.noble_all.deb" &&
  sudo dpkg -i "$ros_apt_deb"

sudo apt update
sudo apt install ros-jazzy-desktop
source /opt/ros/jazzy/setup.bash
echo "$ROS_DISTRO"  # Expected output: jazzy
```

### Install dependencies

**ROS 2 packages, RViz, TF2, and build tools**

```bash
sudo apt update
sudo apt install ros-jazzy-rviz2 ros-jazzy-tf2-ros \
  ros-jazzy-robot-state-publisher ros-jazzy-ament-index-python \
  ros-jazzy-launch ros-jazzy-launch-ros ros-jazzy-rclpy
sudo apt install build-essential cmake python3-colcon-common-extensions \
  python3-rosdep python3-yaml ros-jazzy-ament-cmake ros-jazzy-ament-cmake-python
```

**Gazebo Harmonic and robot control**

Jazzy's `ros-gz-sim` installs the compatible Gazebo Harmonic simulator through ROS vendor packages. Use the ROS 2 APT repository for this setup. [Gazebo installation guide for ROS 2](https://gazebosim.org/docs/harmonic/ros_installation/)

```bash
sudo apt install ros-jazzy-ros-gz-sim ros-jazzy-ros-gz-bridge
sudo apt install ros-jazzy-gz-ros2-control ros-jazzy-controller-manager \
  ros-jazzy-ros2controlcli ros-jazzy-joint-state-broadcaster \
  ros-jazzy-joint-trajectory-controller ros-jazzy-control-msgs \
  ros-jazzy-trajectory-msgs ros-jazzy-action-msgs
```

**Nav2 and SLAM Toolbox**

Nav2 and AMCL navigate on the supplied maps. SLAM Toolbox builds new maps with `slam:=true`. The Depot occupancy map comes with `ros-jazzy-nav2-bringup`.

```bash
sudo apt install ros-jazzy-navigation2 ros-jazzy-nav2-bringup ros-jazzy-slam-toolbox
```

**MoveIt 2 for arm planning**

```bash
sudo apt install ros-jazzy-moveit-ros-move-group ros-jazzy-moveit-kinematics \
  ros-jazzy-moveit-planners-ompl ros-jazzy-moveit-simple-controller-manager \
  ros-jazzy-moveit-ros-visualization
```

**Optional worlds and PNG captures**

Install the tools for Depot, the models and textures for House, or the ROS image viewer as needed.

```bash
sudo apt install curl unzip                         # Depot
sudo apt install ros-jazzy-turtlebot3-gazebo          # House
sudo apt install ros-jazzy-image-view               # Save RGB images
```

### Verify dependencies and build

Run these commands from the repository root.

```bash
source /opt/ros/jazzy/setup.bash
# Run only if rosdep has never been initialized on this machine.
sudo rosdep init
rosdep update
rosdep check --from-paths src --ignore-src --rosdistro jazzy
colcon build --base-paths src --symlink-install --cmake-args -DPython3_EXECUTABLE=/usr/bin/python3
source ./install/local_setup.bash
```

The repository includes the URDF, meshes, demo world, and map. The package manifests define the dependencies checked by `rosdep`.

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

The image includes the workspace and its dependencies. See the [Docker usage guide](./docs/rosmaster-m3-pro/usage.md#docker) for WSLg windows, inspection commands, and shutdown.

## Run and try the robot

Source Jazzy and the workspace in each terminal, from the repository root.

```bash
source /opt/ros/jazzy/setup.bash
source ./install/local_setup.bash
```

### Launchers

| Mode | Command | What it does |
| --- | --- | --- |
| Manual driving | `ros2 launch m3pro_gazebo simulation.launch.py` | Starts Gazebo, the robot controllers, and the ROS–Gazebo bridge for teleoperation. |
| Navigation with a saved map | `ros2 launch m3pro_bringup bringup.launch.py` | Adds Nav2 and RViz. AMCL localizes the robot on the bundled room map. |
| Mapping from scratch | `ros2 launch m3pro_bringup bringup.launch.py slam:=true` | Uses SLAM Toolbox to build a map from LiDAR scans as the robot moves. |
| Headless navigation | `ros2 launch m3pro_bringup bringup.launch.py gui:=false rviz:=false` | Runs Gazebo, Nav2, and AMCL with the Gazebo and RViz windows disabled. |
| Navigation and arm planning | `ros2 launch m3pro_bringup bringup.launch.py moveit_rviz:=true` | Starts navigation and MoveIt 2 with separate RViz windows. |
| Arm planning with a running simulation | `ros2 launch m3pro_moveit arm.launch.py` | Adds MoveIt 2 and its RViz window to an existing simulation. |

The main launcher starts MoveIt 2 and its arm-planning RViz window when `moveit_rviz:=true` is set. The default is `false`. Add `rviz:=false` to open only the MoveIt RViz window while keeping Nav2 running.

Use one simulation launcher at a time. Check startup in a second terminal.

```bash
ros2 control list_controllers
ros2 topic echo --once /scan sensor_msgs/msg/LaserScan --field header
ros2 lifecycle get /bt_navigator  # With Nav2 running
```

Expect active arm and gripper controllers, a scan from `sim_laser`, and an `active` navigator when using the Nav2 launcher. In RViz, enable **LaserScan** to see the returns. Select **Nav2 Goal** and drag the arrow in free space to set a destination and heading. The robot starts at `(0, 0)` in the bundled map. Use **2D Pose Estimate** to reset localization.

### Choose the Nav2 drive style

Use `drive_style` with `bringup.launch.py` to select the motion model for Nav2's MPPI controller.

| `drive_style` | Navigation behavior |
| --- | --- |
| `configured` (default) | Uses the model in `params_file`. The bundled `nav2.yaml` uses `Omni`. |
| `omni` | Selects `Omni`, which allows sideways motion during navigation. |
| `diff_drive` | Selects `DiffDrive`, the differential-drive model. Nav2 moves forward, backward, and turns without commanding sideways motion. |

```bash
ros2 launch m3pro_bringup bringup.launch.py drive_style:=diff_drive
```

The Mecanum base can still move sideways when driven manually.

### Drive the Mecanum base

Use the Gazebo-only launcher or cancel the current Nav2 goal before driving manually. Linear speeds are in m/s and angular speed is in rad/s. Paste this function into the second terminal to send a short movement followed by a stop.

```bash
stop_base() {
  ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist '{}'
}

drive() {
  ros2 topic pub --times 10 --rate 10 /cmd_vel geometry_msgs/msg/Twist \
    "{linear: {x: $1, y: $2}, angular: {z: $3}}"
  stop_base
}

drive  0.15  0     0     # Forward
drive -0.15  0     0     # Backward
drive  0     0.15  0     # Strafe left
drive  0    -0.15  0     # Strafe right
drive  0.12  0.12  0     # Diagonally forward-left
drive  0.12 -0.12  0     # Diagonally forward-right
drive  0     0     0.40  # Rotate left in place
drive  0     0    -0.40  # Rotate right in place
stop_base
```

Run the examples one at a time. Reverse the sign of either linear component to try the other diagonals. If you interrupt a movement with **Ctrl+C**, run `stop_base` afterwards.

### Move the arm and gripper

```bash
ros2 run m3pro_gazebo manipulate flex
ros2 run m3pro_gazebo manipulate open
ros2 run m3pro_gazebo manipulate close
```

Use `manipulate demo` to run all three steps or `manipulate straighten` to return the shoulder and elbow to zero. The terminal prints the outcome once the controller finishes each movement.

Use one joint at a time to level the camera and gripper from a straight arm, then turn the arm to the right while keeping the chassis still. Positions are absolute angles in radians.

```bash
arm_joint() {
  ros2 action send_goal /arm_controller/follow_joint_trajectory \
    control_msgs/action/FollowJointTrajectory \
    "{trajectory: {joint_names: [$1], points: [{positions: [$2], time_from_start: {sec: 3}}]}}"
}

arm_joint arm4_Joiint -1.5708  # Level camera and gripper from a straight arm
arm_joint arm1_Joint  -0.7854  # Turn the arm and camera 45 degrees right
arm_joint arm1_Joint   0.0     # Point forward again
```

`arm4_Joiint` is the joint name in the URDF. In MoveIt **MotionPlanning**, choose the `arm` group and the `flexionado` goal state. **Plan** previews the trajectory and **Execute** sends it to the simulated controller.

### See the camera and save a photo

In RViz, enable **RGB Camera** or **Depth Camera** in **Displays**. The camera follows the arm. For a PNG capture, use the ROS image viewer and right-click the image. [Installation dependencies](#install-dependencies) · [RGB and depth topics](./docs/rosmaster-m3-pro/usage.md#view-the-simulated-camera)

```bash
ros2 run image_view image_view --ros-args \
  -r image:=/camera/color/image_raw \
  -p filename_format:="$PWD/m3pro_camera_$(date +%Y%m%d_%H%M%S)_%04i.png"
```

The PNG is saved in the directory where you run the viewer. To capture the Gazebo or RViz interface, use your desktop screenshot tool.

### Launch a world

From the root of the built workspace, load Jazzy and the workspace, then run one launcher at a time.

```bash
source /opt/ros/jazzy/setup.bash
source ./install/local_setup.bash
```

| Scene | Command | Start in Gazebo `(x, y, z)` in metres | Map at startup |
| --- | --- | --- | --- |
| Demo room | `ros2 launch m3pro_bringup demo_room.launch.xml` | `(0.0, 0.0, 0.01)` | Bundled demo map |
| Depot | `ros2 launch m3pro_bringup depot.launch.py` | `(0.0, 0.0, 0.01)` | `depot.yaml` from Nav2 |
| Warehouse | `ros2 launch m3pro_bringup warehouse.launch.xml` | `(0.0, 0.0, 0.01)` | `warehouse.yaml` from Nav2 |
| House | `ros2 launch m3pro_bringup house.launch.py` | `(-2.0, -0.5, 0.01)` | Generated by SLAM Toolbox |
| Empty world | `ros2 launch m3pro_bringup bringup.launch.py world:=$(ros2 pkg prefix m3pro_gazebo)/share/m3pro_gazebo/worlds/empty_world.world world_name:=default slam:=true` | `(0.0, 0.0, 0.01)` | Generated by SLAM Toolbox |

All four start with yaw `0` rad. The House position follows the ROBOTIS Gazebo launcher used in the TurtleBot3 exercise. Drive the M3 Pro around the house to build the map from its LiDAR. The other three launchers also accept `slam:=true` to map from scratch. [Driving and saving maps](./docs/rosmaster-m3-pro/usage.md#simulation-navigation-and-mapping)

The Empty world scene uses the `empty_world.world` installed by
`m3pro_gazebo`. It has no dedicated launcher in this workspace, so it is
started through `bringup.launch.py`. The `world_name:=default` argument
matches the `<world name="default">` declaration in that file. With
`slam:=true`, SLAM Toolbox builds the map from the simulated LiDAR scans.

The world files are installed from [`./src/m3pro_gazebo/worlds/`](./src/m3pro_gazebo/worlds/). The House launcher finds the models and textures through the ROS package index. On the first run, Depot downloads about 82 MB from Gazebo Fuel into `${XDG_CACHE_HOME:-$HOME/.cache}/m3pro-depot`. Gazebo also retrieves Warehouse props from Fuel. If model downloads delay controller startup, wait for the world to load and relaunch with the populated cache. [World credits and licenses](./src/m3pro_gazebo/worlds/THIRD_PARTY_NOTICES.md)

### Pick up a cube in Depot

With the robot and arm in their initial poses, run the pickup in a second sourced terminal. Restart Depot first if you have already driven the robot or moved the arm.

```bash
bash ./examples/depot/pick_cube.sh --fast
```

The script spawns a 30 mm cube and its stand, then opens, approaches, closes and lifts. It confirms the pickup by measuring the cube height in Gazebo. Omit `--fast` for slower arm movements.

### Stop the launch

Use **Ctrl+C** in the terminal running the launcher. Run `./stop.sh --dry-run` to see which processes belong to this checkout and `./stop.sh` to stop them. [Stopping the simulation](./docs/rosmaster-m3-pro/usage.md#stop-the-simulation)

Earlier tests also covered a completed Nav2 goal, a custom occupancy map, SLAM map generation, MoveIt trajectory execution, and Docker on WSL2. [Test results](./docs/rosmaster-m3-pro/verification.md)

## Documentation

- [Architecture diagrams and launch profiles](./docs/architecture/README.md)
- [Robot components, simulation physics, and controllers](./docs/rosmaster-m3-pro/robot.md)
- [ROS 2 topics, services, and actions](./docs/rosmaster-m3-pro/interfaces.md)
- [Adaptation from Humble to Jazzy](./docs/rosmaster-m3-pro/jazzy-migration.md)
- [Usage and integration into another workspace](./docs/rosmaster-m3-pro/usage.md)
- [Resources for the M3 Pro and this simulation](./resources.md)
- [Sources, downloads, and licenses](./docs/rosmaster-m3-pro/sources.md)
- [Verification and known limitations](./docs/rosmaster-m3-pro/verification.md)
- [Install and use Draw.io in Codex](./docs/skill_drawio/installation.md)
