# ROSMASTER M3 Pro simulation architecture

The current workspace runs the Yahboom ROSMASTER M3 Pro model on ROS 2 Jazzy and Gazebo Harmonic. The views cover the simulated mobile base, arm, gripper, sensors, and the optional navigation and planning stacks. The [robot overview](../rosmaster-m3-pro/robot.md) describes the physical model and its simulated counterparts.

## Diagram index

| View | Editable source | Preview |
| --- | --- | --- |
| System overview | [Draw.io](system-overview.drawio) | [PNG](system-overview.png) |
| Launch and deployment | [Draw.io](launch-and-deployment.drawio) | [PNG](launch-and-deployment.png) |
| Base navigation and map ownership | [Draw.io](base-navigation.drawio) | [PNG](base-navigation.png) |
| Arm planning and trajectory execution | [Draw.io](arm-manipulation.drawio) | [PNG](arm-manipulation.png) |
| TF and sensor frames | [Draw.io](tf-and-sensors.drawio) | [PNG](tf-and-sensors.png) |

![System overview of the ROSMASTER M3 Pro simulation](system-overview.png)

## Launch profile coverage

| Profile | Entry point | Components and data ownership |
| --- | --- | --- |
| Manual simulation | `ros2 launch m3pro_gazebo simulation.launch.py` | Gazebo, bridge, TF from base odometry and the robot model, arm and gripper controllers. Send base commands on `/cmd_vel`. |
| Navigation on a saved map | `ros2 launch m3pro_bringup bringup.launch.py` | Simulation plus Nav2. `map_server` loads and publishes `/map`. AMCL uses the map and scan to publish `map → odom`. The navigation RViz window defaults to enabled. |
| Online mapping | `ros2 launch m3pro_bringup bringup.launch.py slam:=true` | Simulation plus Nav2. SLAM Toolbox publishes `/map` and `map → odom`. Nav2 brings up the map saver service. |
| Optional arm planning | `ros2 launch m3pro_moveit arm.launch.py` | Run alongside an existing simulation. `move_group` plans for the `arm` group and executes through `arm_controller`. The direct trajectory client can also control the gripper. |
| Headless Docker default | `docker run --rm --init -it --name m3pro m3pro:jazzy` | The default image command starts navigation with AMCL and disables both windows. The container runs the simulation, bridge, controllers and Nav2 together. |

The default world and map are `demo_room`. Depot supplies alternate `world`, `world_name` and `map` arguments to the same navigation launcher. The [workspace README](../../README.md#launch-depot-and-pick-up-a-cube) gives the Depot entry point.

## ROS–Gazebo topic boundary

| Direction | Gazebo Transport topic | ROS 2 topic and type |
| --- | --- | --- |
| ROS → Gazebo | `/model/m3pro/cmd_vel` | `/cmd_vel` · `geometry_msgs/msg/Twist` |
| Gazebo → ROS | `/model/m3pro/odometry` | `/odom` · `nav_msgs/msg/Odometry` |
| Gazebo → ROS | `/model/m3pro/tf` | `/tf` · `tf2_msgs/msg/TFMessage` |
| Gazebo → ROS | `/clock` | `/clock` · `rosgraph_msgs/msg/Clock` |
| Gazebo → ROS | `/m3pro/scan` | `/scan` · `sensor_msgs/msg/LaserScan` |
| Gazebo → ROS | `/m3pro/camera/image` | `/camera/color/image_raw` · `sensor_msgs/msg/Image` |
| Gazebo → ROS | `/m3pro/camera/depth_image` | `/camera/depth/image_raw` · `sensor_msgs/msg/Image` |
| Gazebo → ROS | `/m3pro/camera/camera_info` | `/camera/color/camera_info` · `sensor_msgs/msg/CameraInfo` |

Camera bridges are lazy. The arm and gripper actions and `/joint_states` are ROS interfaces exposed by controllers hosted inside the Gazebo server. The [bridge configuration](../../src/m3pro_gazebo/config/bridge.yaml) gives the transport mapping. The [full interface reference](../rosmaster-m3-pro/interfaces.md) includes additional topics, services and actions.

## Sources and scope

- **Launch and deployment.** The [bringup launcher](../../src/m3pro_bringup/launch/bringup.launch.py), [simulation launcher](../../src/m3pro_gazebo/launch/simulation.launch.py), [arm launcher](../../src/m3pro_moveit/launch/arm.launch.py), and [Dockerfile](../../Dockerfile) define the local profiles. The installed Jazzy `nav2_bringup` launch files supplied the navigation velocity remaps and lifecycle launch conditions.
- **Base navigation.** The [Nav2 and SLAM parameters](../../src/m3pro_bringup/config/nav2.yaml) define the two map profiles, obstacle inputs and velocity pipeline. For the main path, `controller_server` publishes `/cmd_vel_nav`, the velocity smoother publishes `/cmd_vel_smoothed`, and the collision monitor publishes `/cmd_vel`.
- **Manipulation.** The [controller configuration](../../src/m3pro_gazebo/config/controllers.yaml), [motion CLI](../../src/m3pro_gazebo/scripts/manipulate), [MoveIt parameters](../../src/m3pro_moveit/config/moveit.yaml), and [semantic robot model](../../src/m3pro_moveit/config/m3pro.srdf) define controller ownership, joints, and execution interfaces.
- **Frames and sensors.** The [URDF](../../src/m3pro_description/urdf/M3Pro.urdf) and [model generator](../../src/m3pro_description/m3pro_description/model.py) define the TF links and simulated sensors. The TF view traces the LiDAR and wrist camera paths and omits the remaining branches.
- **Verification.** These views are source-defined for the default namespace and bundled demo room. The [recorded graph inventory](../rosmaster-m3-pro/interfaces.md#recorded-graph-inventory) provides prior runtime evidence. See [verification](../rosmaster-m3-pro/verificacion.md) for the scope of those runs. A new endpoint-by-endpoint runtime capture and physical kit wiring remain unverified in this documentation pass.

To regenerate the previews with a local Draw.io Desktop executable, run this from the workspace root.

```bash
python3 .agents/skills/ros2-architecture-design-drawio/scripts/export_png.py docs/architecture
```
