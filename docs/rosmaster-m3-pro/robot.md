# ROSMASTER M3 Pro technical overview

The Yahboom ROSMASTER M3 Pro is a mobile manipulator with an omnidirectional base, a servo arm and a wrist-mounted RGB-D camera. Yahboom supplies ROS 2 Humble software for the physical robot. This workspace runs the model on ROS 2 Jazzy and Gazebo Harmonic. [Yahboom specifications](https://www.yahboom.store/products/rosmaster-m3-pro) · [Jazzy adaptation](jazzy-migration.md)

## Components

| Component | Physical robot | Gazebo model |
| --- | --- | --- |
| Base | Aluminium chassis, four independently driven 80 mm Mecanum wheels and rear pendulum suspension. | The base translates forward, sideways or diagonally and rotates in place. |
| Arm and gripper | Five powered arm joints and a single opening motion on the gripper. Yahboom counts the gripper in its six-DOF specification. | Five arm joints are independently controllable. Six linkage joints follow coordinated commands to open and close the gripper. |
| 2D LiDAR | Two time-of-flight scanners mounted at the front left and rear right. | One central 360° LiDAR publishes `/scan` at 10 Hz of simulation time. Its configured range is 0.22–8 m. |
| RGB-D camera | Orbbec DaBai DCW2 above the gripper. The physical driver can publish RGB, depth, infrared and point clouds. | A virtual sensor on the `DCW2` mount follows the arm. It publishes 640 × 400 RGB and depth images at 10 Hz of simulation time, plus camera intrinsics. |
| Onboard computer | Raspberry Pi 5 or Jetson, depending on the kit. | The host runs Gazebo and the ROS 2 nodes. |

[Hardware and kit specifications](https://www.yahboom.store/products/rosmaster-m3-pro) · [DaBai DCW2 driver and streams](https://www.yahboom.net/study/ROSMASTER-M3PRO/15818/) · [Simulation model](../../src/m3pro_description/m3pro_description/model.py) · [ROS camera topics](usage.md#view-the-simulated-camera)

## Physics

Gazebo generates the SDF from the URDF, which defines joint axes and limits, links, mass, inertia and collision geometry. The demo uses Gazebo Harmonic's default DART physics engine. The wheel contacts are approximated as spheres with a 40 mm radius and directional friction to reproduce Mecanum traction. The simulation preserves the gripper's URDF linkage ratios by commanding the six joints together. [URDF](../../src/m3pro_description/urdf/M3Pro.urdf) · [Model generation](../../src/m3pro_description/m3pro_description/model.py) · [Gazebo physics engines](https://gazebosim.org/api/sim/8/physics.html)

## Controllers and interfaces

| Controller | Interface | Role |
| --- | --- | --- |
| Gazebo `MecanumDrive` | `/cmd_vel` (`geometry_msgs/msg/Twist`) | Commands the four wheels from longitudinal, lateral and angular velocity. Publishes odometry via the ROS–Gazebo bridge. |
| `arm_controller` | `/arm_controller/follow_joint_trajectory` | Position trajectories in radians for all five arm joints or a requested subset. |
| `gripper_controller` | `/gripper_controller/follow_joint_trajectory` | Position trajectories across the six linkage joints for opening and closing. |
| `joint_state_broadcaster` | `/joint_states` | Publishes measured joint positions and velocities. |

`gz_ros2_control` connects the arm and gripper controllers to Gazebo. The controller manager is configured for 100 Hz. Nav2 uses an omnidirectional MPPI controller and sends velocity commands to the base. MoveIt 2 plans arm motion and sends trajectories to `arm_controller`. [Controller configuration](../../src/m3pro_gazebo/config/controllers.yaml) · [Nav2 configuration](../../src/m3pro_bringup/config/nav2.yaml) · [MoveIt configuration](../../src/m3pro_moveit/config/moveit.yaml)

See the [ROS 2 interface reference](interfaces.md) for topics, services and actions. The [README experiments](../../README.md#run-and-try-the-robot) cover driving, moving one joint, saving a camera image and picking up a cube.
