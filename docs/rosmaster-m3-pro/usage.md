# Usage and integration

## Docker

Build and run the image from the repository root:

```bash
docker build -t m3pro:jazzy .
docker run --rm --init -it --name m3pro m3pro:jazzy
```

On Docker Desktop with WSL integration disabled, use `docker.exe` for the headless commands. The container runs Gazebo and Nav2 without windows and uses Mesa software rendering for the simulated LiDAR. From another terminal, wait for the controllers to become active, then run the demonstration:

```bash
docker exec m3pro m3pro-entrypoint ros2 service call \
  /controller_manager/list_controllers controller_manager_msgs/srv/ListControllers '{}'
docker exec m3pro m3pro-entrypoint ros2 run m3pro_gazebo manipulate demo
```

Use `docker stop m3pro` or press **Ctrl+C** in the launch terminal to stop it. For another launch, pass the desired ROS command after the image name.

On WSLg with Docker Desktop WSL integration enabled, this command forwards Gazebo and RViz to the WSLg X11 display:

```bash
docker run --rm --init -it --name m3pro \
  -e DISPLAY -e QT_X11_NO_MITSHM=1 \
  --mount type=bind,source=/mnt/wslg/.X11-unix,target=/tmp/.X11-unix,readonly \
  m3pro:jazzy ros2 launch m3pro_bringup bringup.launch.py
```

The graphical example also defaults to software rendering. When GPU-accelerated Windows rendering is the priority, use the native WSLg workspace launch with the host's D3D12 setup.

## Simulation, navigation, and mapping

For a native installation, source Jazzy and `install/local_setup.bash` in each terminal before running the following examples.

| Command | Result |
| --- | --- |
| `ros2 launch m3pro_gazebo simulation.launch.py` | Gazebo, model, ROS bridge, and arm and gripper controllers |
| `ros2 launch m3pro_bringup bringup.launch.py` | Gazebo, AMCL, Nav2, and RViz |
| `ros2 launch m3pro_bringup bringup.launch.py slam:=true` | Mapping with SLAM Toolbox and Nav2 |
| `ros2 launch m3pro_bringup bringup.launch.py gui:=false rviz:=false` | Nav2 and Gazebo without windows, with headless LiDAR rendering |
| `ros2 launch m3pro_moveit arm.launch.py` | MoveIt arm planning in a second RViz window, with the simulation already running |

Send an example goal from RViz or from the terminal:

```bash
ros2 action send_goal /navigate_to_pose nav2_msgs/action/NavigateToPose \
  '{pose: {header: {frame_id: map}, pose: {position: {x: 1.1, y: -0.75}, orientation: {w: 1.0}}}}'
```

To build a map, start in SLAM mode and drive around the world. Positive `x` drives forward and negative `y` drives right. If you send manual commands to `/cmd_vel`, send a zero-velocity command after moving:

```bash
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist '{linear: {x: 0.15}}'
sleep 2
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist '{}'
```

Save the occupancy map to a writable directory:

```bash
ros2 run nav2_map_server map_saver_cli -f "$PWD/my_map"
```

### Use a different map or world

The [world launchers](../../README.md#launch-a-world) set up the demo room, Depot, Warehouse, and House. The generic launch accepts `x_pose`, `y_pose`, `z_pose` in metres and `yaw` in radians for the Gazebo spawn. With a saved map, set the localization pose separately in AMCL or RViz when changing the Gazebo spawn.

For a different map of the same Gazebo world, restart the launch with the absolute path to the occupancy YAML. Keep the image referenced by `image:` available at the path specified in that YAML.

```bash
ros2 launch m3pro_bringup bringup.launch.py map:=/absolute/path/my_map.yaml
```

When changing the scene, pass the matching Gazebo world and occupancy map together. `world_name` is the value of the SDF `<world name="…">` attribute.

```bash
ros2 launch m3pro_bringup bringup.launch.py \
  world:=/absolute/path/warehouse.sdf world_name:=warehouse \
  map:=/absolute/path/warehouse.yaml
```

If the map origin differs from the demo, update the AMCL initial pose in a copy of the configuration and pass `params_file:=/absolute/path/nav2.yaml`. You can also use **2D Pose Estimate** in RViz. Set `set_initial_pose: false` if AMCL should wait for an initial pose from the operator.

### Use a different RViz layout

The navigation launch reads the repository's `navigation.rviz`. RViz display settings, camera, fixed frame, and tools come from that file. Other robots or course exercises can use different profiles under the same ROS distribution. To load another profile:

```bash
ros2 launch m3pro_bringup bringup.launch.py rviz_config:=/absolute/path/navigation.rviz
```

Profiles used for navigation should use `map` as the fixed frame and the M3 Pro topic names, including `/robot_description`, `/map`, and `/scan`. The MoveIt window has its own profile for the arm.

### View the simulated camera

In the navigation RViz window, enable **RGB Camera** or **Depth Camera** in **Displays**. The simulated sensor follows the vendor's `DCW2` mount on the arm's `arm4` link, above the gripper. The camera renders 640 × 400 frames at 10 Hz of simulation time when a subscriber requests them.

| Topic | Message | Data |
| --- | --- | --- |
| `/camera/color/image_raw` | `sensor_msgs/msg/Image` | RGB images |
| `/camera/depth/image_raw` | `sensor_msgs/msg/Image` | Depth in metres (`32FC1`) |
| `/camera/color/camera_info` | `sensor_msgs/msg/CameraInfo` | Image dimensions and camera intrinsics |

Use `ros2 topic list -t | grep /camera/` to see the streams and `ros2 topic echo --once /camera/color/camera_info` to inspect the intrinsics.

## Move the arm and the gripper

With the original bringup launch running, issue these commands from a second sourced terminal:

```bash
ros2 run m3pro_gazebo manipulate flex
ros2 run m3pro_gazebo manipulate open
ros2 run m3pro_gazebo manipulate close
```

`manipulate demo` runs flex, open, and close in order. `manipulate straighten` returns the shoulder and elbow to zero. On success the client prints `Arm flexed.`, `Gripper opened.`, or `Gripper closed.`, as appropriate. If the goal fails, the client prints the controller's explanation and returns a nonzero exit code. The underlying ROS action keeps its regular result fields.

To send your own arm trajectory, use the standard ROS action. Positions are target angles in radians:

```bash
ros2 action send_goal /arm_controller/follow_joint_trajectory \
  control_msgs/action/FollowJointTrajectory \
  '{trajectory: {joint_names: [arm2_Joint, arm3_Joint], points: [{positions: [0.35, 0.50], time_from_start: {sec: 2}}]}}'
```

The gripper uses a separate trajectory controller. The provided open and close commands coordinate its six linkage joints. This is a position-based simulation of the linkage.

MoveIt 2 plans for the arm and sends trajectories to the same arm controller. It supports joint targets and position-only inverse kinematics. To check for collisions with objects in the environment, add those objects to the MoveIt planning scene.

## Stop the simulation

From the repository root, preview the processes attributed to this checkout and then stop them:

```bash
./stop.sh --dry-run
./stop.sh
```

The script uses the launcher's installation prefix to find its children, including children left running after an interrupted launch. It tries an interrupt first, followed by termination and a forced stop for any remaining matching processes. This assumes the workspace is installed inside the checkout, as in the README. A process started by an older launch may need to be stopped manually if it has no surviving launcher or path that identifies this checkout.

## Reuse in another workspace

Copy or import the four packages under `src/` in the destination workspace and retain the license. Resolve dependencies with `rosdep install` and build with `colcon build`.

- `m3pro_description` exposes `m3pro_description.model.robot_model()` to generate the robot description. The ROS package index resolves mesh paths.
- `m3pro_gazebo` exposes `simulation.launch.py` for the simulation and controllers.
- `m3pro_bringup` exposes `bringup.launch.py` with arguments to override the world, map, Nav2 parameters, and RViz profile.
- `m3pro_moveit` exposes `arm.launch.py` for use with the simulation or a controller that exposes the expected arm action.

The interface includes `/cmd_vel` (`Twist`), `/odom`, `/scan`, `/joint_states`, `/tf`, `/tf_static`, `/clock`, `/navigate_to_pose`, `/arm_controller/follow_joint_trajectory`, and `/gripper_controller/follow_joint_trajectory`. Set `use_sim_time: true` on nodes that consume simulation data. The example runs one robot with global topics.
