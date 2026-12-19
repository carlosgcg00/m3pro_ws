# ROSMASTER M3 Pro simulation architecture

The editable views in `docs/architecture/` describe the current ROS 2 Jazzy and Gazebo Harmonic workspace in the default namespace. The reference world is `demo_room`. [Robot model and simulation context](../rosmaster-m3-pro/robot.md)

**Evidence mode — source-defined; runtime unobserved.** A read-only ROS 2 discovery query on 2026-12-19 returned no nodes in the current WSL shell. The architecture uses the workspace source and the installed Jazzy launch files. The earlier graph inventory supports some interface names. Endpoint QoS, timing and lifecycle state in the current session remain unverified. [Recorded graph inventory](../rosmaster-m3-pro/interfaces.md#recorded-graph-inventory)

## Views

| ID | Viewpoint / level | Question | Profiles | Parent | Artifacts |
| --- | --- | --- | --- | --- | --- |
| CTX-01 | Context / L0–L1 | Which responsibilities belong to the simulation, Nav2 and MoveIt? | All | — | [Draw.io](system-overview.drawio) · [PNG](system-overview.png) |
| DEP-01 | Deployment / L2 | What starts from each entry point, and where does Controller Manager run? | All | CTX-01 | [Draw.io](launch-and-deployment.drawio) · [PNG](launch-and-deployment.png) |
| ROS-01 | Communication / L3 | How does Nav2 deliver a velocity command to Gazebo? | Saved map, online SLAM, Docker | CTX-01 | [Draw.io](base-navigation.drawio) · [PNG](base-navigation.png) |
| ROS-02 | Communication / L3 | Who publishes the saved occupancy grid and `map → odom`? | Saved map, Docker | ROS-01 | [Draw.io](04-L3-ROS-saved-map.drawio) · [PNG](04-L3-ROS-saved-map.png) |
| ROS-03 | Communication / L3 | Who publishes the live occupancy grid and `map → odom`? | Online SLAM | ROS-01 | [Draw.io](05-L3-ROS-online-slam.drawio) · [PNG](05-L3-ROS-online-slam.png) |
| ROS-04 | Communication / L3 | Which actions drive the simulated arm and gripper? | All, with the MoveIt overlay identified | CTX-01 | [Draw.io](arm-manipulation.drawio) · [PNG](arm-manipulation.png) |
| TF-01 | Coordinate frames / L3 | Which transforms connect odometry to the LiDAR and RGB-D optical frame? | All | CTX-01 | [Draw.io](tf-and-sensors.drawio) · [PNG](tf-and-sensors.png) |

![System overview of the ROSMASTER M3 Pro simulation](system-overview.png)

[architecture.json](architecture.json) records canonical IDs, profile membership, interface types and endpoint roles, TF parent relations and source references. Draw.io objects link to those records using editable properties.

## Launch profiles

| Profile | Entry point | Components and data ownership |
| --- | --- | --- |
| Manual | `ros2 launch m3pro_gazebo simulation.launch.py` | Gazebo, bridge, TF, arm and gripper controllers. A manual ROS publisher can send base commands on `/cmd_vel`. |
| Saved map | `ros2 launch m3pro_bringup bringup.launch.py` | Simulation plus Nav2. `map_server` loads and publishes `/map`. AMCL uses the map and scan to publish `map → odom`. |
| Online SLAM | `ros2 launch m3pro_bringup bringup.launch.py slam:=true` | Simulation plus Nav2. SLAM Toolbox publishes `/map` and `map → odom`. Nav2 starts the map saver. |
| Docker | `docker run --rm --init -it --name m3pro m3pro:jazzy` | Saved-map profile with `gui:=false rviz:=false` in the same container. |
| MoveIt overlay | `ros2 launch m3pro_moveit arm.launch.py` | Adds `move_group` and optional MoveIt RViz to a running simulation. The `arm` group executes through `arm_controller`. |

Depot is an alternate world and map selection for these launchers using the `world`, `world_name` and `map` arguments. [Depot example](../../README.md#launch-depot-and-pick-up-a-cube)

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

Camera bridges are lazy. The ROS arm and gripper actions and `/joint_states` come from controllers hosted in the Gazebo server. [Bridge configuration](../../src/m3pro_gazebo/config/bridge.yaml) · [Interface reference](../rosmaster-m3-pro/interfaces.md)

## Sources and scope

- The launchers define the simulation, Nav2, optional RViz and the MoveIt overlay. The image command supplies the headless defaults. [Bringup](../../src/m3pro_bringup/launch/bringup.launch.py) · [Simulation](../../src/m3pro_gazebo/launch/simulation.launch.py) · [MoveIt](../../src/m3pro_moveit/launch/arm.launch.py) · [Dockerfile](../../Dockerfile)
- The installed Jazzy `nav2_bringup` launch files define the velocity remaps and localization branches. The repository parameters define the collision monitor, costmap inputs and mapping mode. The base view follows the normal controller path. [Nav2 parameters](../../src/m3pro_bringup/config/nav2.yaml)
- Joint controller allocation and action clients come from the simulated hardware model, controller configuration and planning settings. [Controllers](../../src/m3pro_gazebo/config/controllers.yaml) · [Trajectory CLI](../../src/m3pro_gazebo/scripts/manipulate) · [MoveIt configuration](../../src/m3pro_moveit/config/moveit.yaml) · [Semantic robot model](../../src/m3pro_moveit/config/m3pro.srdf)
- The frame view follows the simulated LiDAR and wrist camera branches. Wheel, gripper and other model branches are outside that view. Physical kit wiring is outside this architecture. [URDF](../../src/m3pro_description/urdf/M3Pro.urdf) · [Model generator](../../src/m3pro_description/m3pro_description/model.py)

## Validation and export

The architecture and Draw.io validators report zero errors. The model reports incomplete subscriber roles where these views cover a bridge publisher without a source-defined consumer in the selected profile. This applies to the camera topics and to `/scan` and `/odom` in manual and MoveIt profiles.

All seven PNGs were exported with Draw.io Desktop and reviewed at native size and 960 px width. The embedded XML was checked against the editable diagrams. To validate and export from the workspace root with a local Draw.io Desktop executable, run:

```bash
skill=.agents/skills/ros2-architecture-design-drawio
output=docs/architecture
python3 "$skill/scripts/validate_architecture.py" "$output/architecture.json"
python3 "$skill/scripts/validate_diagram.py" "$output" --model "$output/architecture.json"
python3 "$skill/scripts/export_png.py" "$output"
python3 "$skill/scripts/validate_diagram.py" "$output" --model "$output/architecture.json" --require-png
```
