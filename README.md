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

## Run and try the robot

Source Jazzy and the workspace in each terminal, from the repository root.

```bash
source /opt/ros/jazzy/setup.bash
source install/local_setup.bash
```

### Launchers

| What to run | Command |
| --- | --- |
| Gazebo, Nav2, AMCL and RViz with the bundled room | `ros2 launch m3pro_bringup bringup.launch.py` |
| Gazebo and the robot controllers for manual driving | `ros2 launch m3pro_gazebo simulation.launch.py` |
| Mapping with SLAM Toolbox | `ros2 launch m3pro_bringup bringup.launch.py slam:=true` |
| Nav2 and Gazebo on a machine without a display | `ros2 launch m3pro_bringup bringup.launch.py gui:=false rviz:=false` |
| MoveIt planning in a second RViz window, with the simulation already running | `ros2 launch m3pro_moveit arm.launch.py` |

Use one simulation launcher at a time. Check startup in a second terminal.

```bash
ros2 control list_controllers
ros2 topic echo --once /scan sensor_msgs/msg/LaserScan --field header
ros2 lifecycle get /bt_navigator  # With Nav2 running
```

Expect active arm and gripper controllers, a scan from `sim_laser`, and an `active` navigator when using the Nav2 launcher. In RViz, enable **LaserScan** to see the returns. Select **Nav2 Goal** and drag the arrow in free space to set a destination and heading. The robot starts at `(0, 0)` in the bundled map. Use **2D Pose Estimate** to reset localization.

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

In RViz, enable **RGB Camera** or **Depth Camera** in **Displays**. The camera follows the arm. For a PNG capture, use the ROS image viewer and right-click the image. [RGB and depth topics](docs/uso.md#view-the-simulated-camera)

```bash
sudo apt install ros-jazzy-image-view  # If image_view is missing
ros2 run image_view image_view --ros-args \
  -r image:=/camera/color/image_raw \
  -p filename_format:="$PWD/m3pro_camera_$(date +%Y%m%d_%H%M%S)_%04i.png"
```

The PNG is saved in the directory where you run the viewer. To capture the Gazebo or RViz interface, use your desktop screenshot tool.

### Launch Depot and pick up a cube

Depot is a larger warehouse with an occupancy map supplied by Nav2. The first run downloads about 82 MB from Gazebo Fuel and caches the model under `${XDG_CACHE_HOME:-$HOME/.cache}/m3pro-depot`. [Sources and downloads](docs/fuentes.md)

```bash
sudo apt install curl unzip ros-jazzy-nav2-minimal-tb4-sim
world="$(bash examples/depot/prepare_world.sh)" && \
  ros2 launch m3pro_bringup bringup.launch.py \
    world:="$world" world_name:=depot \
    map:="$(ros2 pkg prefix --share nav2_bringup)/maps/depot.yaml"
```

With the robot and arm in their initial poses, run the pickup in a second sourced terminal. Restart Depot first if you have already driven the robot or moved the arm.

```bash
bash examples/depot/pick_cube.sh --fast
```

The script spawns a 30 mm cube and its stand, then opens, approaches, closes and lifts. It confirms the pickup by measuring the cube height in Gazebo. Omit `--fast` for slower arm movements.

### Stop the launch

Use **Ctrl+C** in the terminal running the launcher. Run `./stop.sh --dry-run` to see which processes belong to this checkout and `./stop.sh` to stop them. [Stopping the simulation](docs/uso.md#stop-the-simulation)

Earlier tests also covered a completed Nav2 goal, a custom occupancy map, SLAM map generation, MoveIt trajectory execution, and Docker on WSL2. [Test results](docs/verificacion.md)

## Packages and documentation

| Package | Contents |
| --- | --- |
| `m3pro_description` | URDF, meshes, and model generation for ROS 2 and Gazebo |
| `m3pro_gazebo` | Demo world, LiDAR and RGB-D bridge, arm and gripper controllers, and motion CLI |
| `m3pro_bringup` | Nav2, AMCL, SLAM, RViz configuration, and occupancy map |
| `m3pro_moveit` | Arm group, named poses, kinematics, OMPL, and MoveIt RViz profile |

- [Robot specifications and adaptation from Humble to Jazzy](docs/migracion-jazzy.md)
- [Usage and integration into another workspace](docs/uso.md)
- [Resources for the M3 Pro and this simulation](resources.md)
- [Sources, downloads, and licenses](docs/fuentes.md)
- [Verification and known limitations](docs/verificacion.md)
