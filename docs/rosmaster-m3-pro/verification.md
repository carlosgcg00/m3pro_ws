# Verification

Reference environment checked on 15/12/2026. Ubuntu 24.04.5 on WSL2, ROS 2 Jazzy, Gazebo Sim 8.15.0 (Harmonic), Nav2 1.3.14, SLAM Toolbox 2.8.5, and MoveIt 2 2.12.4. Runtime checks used isolated ROS domains and Gazebo partitions.

| Check | Result |
| --- | --- |
| Dependencies | `rosdep check` passed on the reference machine. |
| Clean build | Four packages compiled outside the workspace's build and install trees. The launch ran from `/tmp` using the clean install prefix. |
| Simulation and bridge | The model spawned. `/scan` used `sim_laser`, `/odom` used `odom`, and `/joint_states` published. |
| Nav2 with the demo map | `NavigateToPose` completed a goal at `(1.10, -0.75)` m. Final odometry was `(0.912, -0.596)` m and the Gazebo model pose was `(0.940, -0.613)` m. Nav2 uses the map estimate with a 0.25 m tolerance. |
| Arm trajectory | `FollowJointTrajectory` completed a shoulder and elbow flexion request of 0.35 and 0.50 rad. At completion the simulated states were 0.33 and 0.48 rad. |
| Gripper and terminal feedback | The installed `manipulate` command flexed the arm and completed a close, open, close cycle with the normal bringup launch. All six joints tracked the linkage ratios, and the leading joint measured −0.994, −0.160, and −0.985 rad at the three goal completions. A test at the zero travel stop stalled on a subsequent close and returned a failure message; the open preset now stays inside the travel range. |
| Custom occupancy map | The launch accepted an absolute `map:=` override. The live `map_server` reported the supplied path to a separate copy of the demo YAML and image. |
| SLAM Toolbox | Published a 153 × 152 cell `/map` in the startup check. |
| MoveIt 2 with OMPL | `MoveGroup` planned and executed the flexion. In the regression check with the gripper closed, the elbow reached 0.488 rad for a 0.50 rad target. |
| Graphical startup | Gazebo and RViz started according to their logs. RViz reported a GLSL shader message while loading the map on WSLg. Both processes and Nav2 continued running. |
| Docker Desktop on WSL2 (16/12/2026) | The image built all four packages. In headless mode, Gazebo spawned the robot, `/scan` returned a message with frame `sim_laser`, Nav2 reached its active state, and `manipulate demo` completed all three movements. The WSLg launch also started Gazebo and initialized RViz OpenGL with software rendering. |
| Simulated RGB-D camera (17/12/2026) | In headless Depot, ROS received 640 × 400 RGB (`rgb8`), depth (`32FC1`), and camera-intrinsics messages. All three used `m3pro_camera_optical_frame`. Moving the arm moved the optical frame in TF and changed the RGB view from above the robot to the aisle ahead. |
| Depot cube pickup (17/12/2026) | Gazebo started with the locally cached Depot model and Nav2 became active. With the robot in its initial pose, `bash examples/depot/pick_cube.sh --fast` raised the cube from 0.235 m to 0.267 m. Gazebo's cube pose was used to verify the pickup after the gripper reported a closing tolerance error. |
| Mecanum base commands (17/12/2026) | Odometry confirmed forward and reverse, lateral travel in both directions, both forward diagonals, and rotation in both directions. Each run ended with a zero velocity command, after which all measured velocity components were below 0.02 in their respective units. |

The pickup check covers the supplied cube on its stand and the documented arm poses. MoveIt may log `No 3D sensor plugin(s) defined for octomap updates` because its scene uses the robot geometry and explicitly added objects.

To check another installation, follow the [usage guide](usage.md) and run:

```bash
ros2 control list_controllers
ros2 topic echo --once /scan --field header
ros2 topic echo --once /odom --field pose.pose
ros2 run tf2_ros tf2_echo map base_footprint
```

If RViz fails to open on Wayland, ROS documents using `QT_QPA_PLATFORM=xcb`. The map shader message is tracked by the RViz project. [ROS Jazzy troubleshooting](https://docs.ros.org/en/jazzy/How-To-Guides/Installation-Troubleshooting.html#cannot-start-rviz2) · [RViz issue](https://github.com/ros2/rviz/issues/463)
