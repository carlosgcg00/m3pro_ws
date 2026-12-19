# World sources and credits

| Local world | Source and changes |
| --- | --- |
| `demo_room.sdf` | Created for the M3 Pro workspace. |
| `depot.sdf` | From `nav2_minimal_tb4_sim` 1.0.1. Expanded the Xacro condition to keep SceneBroadcaster in the local SDF. The launch prepares a cached copy that references the downloaded Depot model. |
| `warehouse.sdf` | From `nav2_minimal_tb4_sim` 1.0.1, copied unchanged. Gazebo resolves the model URIs from Fuel. |
| `house.world` | Adapted from `turtlebot3_house.world` in `turtlebot3_gazebo` 2.3.7 for Jazzy. Renamed the world and outer model and normalized line endings. Its models and textures come from the installed TurtleBot3 package. |

Thanks to the [Nav2 simulation contributors](https://github.com/ros-navigation/nav2_minimal_turtlebot_simulation) for the Depot and Warehouse world definitions, and to [ROBOTIS and the TurtleBot3 contributors](https://github.com/ROBOTIS-GIT/turtlebot3_simulations/tree/jazzy/turtlebot3_gazebo) for the House world, model and reference launchers.

The House spawn follows the [original House launcher](https://github.com/ROBOTIS-GIT/turtlebot3_simulations/blob/jazzy/turtlebot3_gazebo/launch/turtlebot3_house.launch.py) and its [spawn helper](https://github.com/ROBOTIS-GIT/turtlebot3_simulations/blob/jazzy/turtlebot3_gazebo/launch/spawn_turtlebot3.launch.py). Depot keeps the M3 Pro pickup demo's origin, and Warehouse uses the free space at the origin of its matching occupancy map.

The source packages declare Apache 2.0. See the [license text](../../../LICENSE). The models referenced by Fuel URIs are retrieved separately. Their authorship and license information belongs to each model's Fuel entry, including [Depot by Open Robotics](https://app.gazebosim.org/OpenRobotics/fuel/models/Depot). The Depot and Warehouse occupancy maps are provided by [Nav2 Bringup](https://github.com/ros-navigation/navigation2/tree/jazzy/nav2_bringup/maps).
