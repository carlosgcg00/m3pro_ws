# ROSMASTER M3 Pro and the Jazzy adaptation

## Yahboom hardware

The **ROSMASTER M3 Pro** has four Mecanum wheels, an arm with five powered joints and a gripper, two 2D LiDARs, and a depth camera. Yahboom markets the arm and gripper together as **6 DOF**. Raspberry Pi 5 and Jetson variants are available. [Manufacturer specifications](https://github.com/YahboomTechnology/ROSMASTER-M3PRO/blob/main/README.md)

The vendor software targets **ROS 2 Humble**. Yahboom's Humble installation guide uses Ubuntu 22.04. For the Raspberry Pi 5 and Jetson Nano variants, Yahboom documents running Humble in a container. [Humble installation guide](https://www.yahboom.net/study/ROSMASTER-M3PRO/15895/) · [Docker on the robot](https://www.yahboom.net/study/ROSMASTER-M3PRO/15768/)

## Adaptation in this repository

The repository reuses the URDF and meshes from a pinned public revision. Yahboom's robot image remains the reference for physical hardware. The simulation generates an SDF model at launch and publishes the ROS robot description using `robot_state_publisher`.

- **Base.** The simulation adapts the four wheel joints and uses Harmonic's Mecanum plugin. It approximates roller contact with spherical surfaces and directional friction.
- **Navigation.** The bridge provides the simulated clock, odometry, transforms, and scan. Nav2 sends `Twist` commands through the bridge. AMCL uses its omnidirectional motion model, and MPPI uses `Omni`. The demo map corresponds to the included world.
- **Sensors.** A virtual central 360-degree LiDAR supplies scans for the demo. The description retains the vendor's camera and dual-LiDAR frames.
- **Arm.** `gz_ros2_control` connects the five arm joints to a trajectory controller. MoveIt 2 plans arm trajectories and sends them through `FollowJointTrajectory`.
- **Gripper.** A second trajectory controller coordinates the six linkage joints. The open and close presets use the signs specified by the vendor URDF. The leading joint starts at −0.45 rad and moves between the open preset at −0.15 rad and closed preset at −1.0 rad. The open preset stays inside the travel range so the simulation can close again after opening.
- **Jazzy.** The setup uses Gazebo Harmonic, `ros_gz`, and `gz_ros2_control`. The package manifests and installed launch files let other Jazzy workspaces use the packages as an overlay.

The reference platform is **Ubuntu 24.04 + Jazzy + Harmonic**. See [verification](verification.md) for what was exercised in simulation. Running on the physical robot requires porting its drivers, checking the interfaces, and validating the hardware. [Gazebo and ROS compatibility](https://gazebosim.org/docs/harmonic/ros_installation/) · [Nav2 setup](https://docs.nav2.org/jazzy/configuration_and_development/first_time_robot_setup_guide/gazebo/) · [Gazebo control](https://control.ros.org/jazzy/doc/gz_ros2_control/doc/index.html)
