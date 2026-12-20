# Sources and downloads

| Source | Use | Last Accessed |
| --- | --- | --- |
| [YahboomTechnology/ROSMASTER-M3PRO](https://github.com/YahboomTechnology/ROSMASTER-M3PRO) | Robot specifications and the official Humble environment | 15/12/2026 |
| [M3 Pro Humble installation](https://www.yahboom.net/study/ROSMASTER-M3PRO/15895/) | Ubuntu 22.04 and ROS 2 Humble | 15/12/2026 |
| [Humble in Docker for the M3 Pro](https://www.yahboom.net/study/ROSMASTER-M3PRO/15768/) | Raspberry Pi 5 and Jetson Nano with Yahboom's image | 15/12/2026 |
| [Yahboom Nav2](https://www.yahboom.net/study/ROSMASTER-M3PRO/15810/) | Physical robot navigation reference | 15/12/2026 |
| [Yahboom MoveIt 2 setup](https://www.yahboom.net/study/ROSMASTER-M3PRO/15855/) | Arm motion planning reference | 15/12/2026 |
| [dimwael/yahboom_m3pro_description @ bdac682](https://github.com/dimwael/yahboom_m3pro_description/tree/bdac682e57a8eeaf7b18eece44bfbfc54de98e8a) | Vendor URDF, STL meshes in meters, and gripper direction reference | 15/12/2026 |
| [Gazebo Harmonic and ROS 2](https://gazebosim.org/docs/harmonic/ros_installation/) | Compatible distributions | 15/12/2026 |
| [Spawning models in Gazebo](https://gazebosim.org/docs/harmonic/ros2_spawn_model/) | Model insertion and ROS integration | 15/12/2026 |
| [MecanumDrive in Gazebo Sim 8](https://gazebosim.org/api/sim/8/classgz_1_1sim_1_1systems_1_1MecanumDrive.html) | Wheel control and odometry | 15/12/2026 |
| [gz_ros2_control for Jazzy](https://control.ros.org/jazzy/doc/gz_ros2_control/doc/index.html) | Simulated joint interfaces | 15/12/2026 |
| [Joint trajectory controller](https://control.ros.org/jazzy/doc/ros2_controllers/joint_trajectory_controller/doc/userdoc.html) | Arm and gripper action interfaces | 15/12/2026 |
| [Nav2 on Gazebo](https://docs.nav2.org/jazzy/configuration_and_development/first_time_robot_setup_guide/gazebo/) | Scan, TF, localization, and navigation | 15/12/2026 |
| [Navigation2, Jazzy branch](https://github.com/ros-navigation/navigation2/tree/jazzy/nav2_bringup) | Upstream Nav2 parameters and RViz profile | 15/12/2026 |
| [MoveIt 2 controller configuration](https://github.com/moveit/moveit2_tutorials/blob/main/doc/examples/controller_configuration/controller_configuration_tutorial.rst) | Integration with `FollowJointTrajectory` | 15/12/2026 |
| [RViz map shader issue](https://github.com/ros2/rviz/issues/463) | Known map rendering message | 15/12/2026 |
| [Jazzy troubleshooting for Wayland](https://docs.ros.org/en/jazzy/How-To-Guides/Installation-Troubleshooting.html#cannot-start-rviz2) | Running Qt on XWayland if RViz fails to start | 15/12/2026 |
| [Official ROS Docker image](https://hub.docker.com/_/ros) | Jazzy ROS Base on Ubuntu Noble for the container | 16/12/2026 |
| [Docker Desktop CLI](https://docs.docker.com/desktop/features/desktop-cli/) | Docker Desktop commands on the reference WSL machine | 16/12/2026 |
| [Open Robotics Depot model archive](https://fuel.gazebosim.org/1.0/openrobotics/models/depot/tip/depot.zip) | Downloaded on demand for the Depot example | 17/12/2026 |
| [Gazebo Fuel documentation](https://gazebosim.org/docs/harmonic/fuel_insert/) | Model retrieval and use in Gazebo Harmonic | 17/12/2026 |
| [ROS Jazzy image viewer](https://github.com/ros-perception/image_pipeline/blob/jazzy/image_view/src/image_view_node.cpp#L229-L257) | Right-click capture from the camera topic | 17/12/2026 |
| [Yahboom M3 Pro product specifications](https://www.yahboom.store/products/rosmaster-m3-pro) | Chassis, suspension, wheels, LiDAR positions, and computer options | 18/12/2026 |
| [Yahboom DaBai DCW2 documentation](https://www.yahboom.net/study/ROSMASTER-M3PRO/15818/) | Camera hardware and physical ROS 2 streams | 18/12/2026 |
| [Gazebo Harmonic physics engines](https://gazebosim.org/api/sim/8/physics.html) | Default DART engine and supported physics configuration | 18/12/2026 |

## Inventory

- The workspace retains the [vendor URDF](../../src/m3pro_description/urdf/M3Pro.urdf), [STL files](../../src/m3pro_description/meshes), and [license](../../src/m3pro_description/LICENSE). The URDF and meshes were checked byte for byte against the original GitHub archive. The temporary archive had SHA-256 `21fe6a3665aeb600745247c9c5414f618f4f05db8862102186bbb692071ddd34`. The archive, extracted upstream tree, and old generated test models were removed.
- The navigation YAML and RViz configuration derive from `nav2_bringup`, distributed under Apache-2.0. The demo world and map were created for this project.
- Depot and Warehouse use local world definitions from `nav2_minimal_tb4_sim` and the matching occupancy maps from `nav2_bringup`. The Depot launcher caches the Fuel model through `prepare_depot_world`. The pickup cube and stand are defined in this repository.
- House uses a local adaptation of the world definition from `turtlebot3_gazebo` and the models and textures provided by that installed package. The spawn position follows the original House launcher. [World sources and credits](../../src/m3pro_gazebo/worlds/THIRD_PARTY_NOTICES.md)
- The reference machine already had Jazzy, Gazebo Harmonic, Nav2, SLAM Toolbox, RViz, MoveIt 2, and ros2_control. The package manifests list the dependencies. See the [README](../../README.md) to install them on another machine.
