"""Launch the House world with a saved map or optional SLAM."""
from ament_index_python.packages import get_package_share_path
from launch import LaunchDescription
from launch.actions import (
    AppendEnvironmentVariable, DeclareLaunchArgument, GroupAction, IncludeLaunchDescription,
)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    bringup = get_package_share_path("m3pro_bringup")
    gazebo = get_package_share_path("m3pro_gazebo")
    models = PathJoinSubstitution([FindPackageShare("turtlebot3_gazebo"), "models"])
    textures = PathJoinSubstitution([
        models, "turtlebot3_house", "cafe_table", "materials", "textures",
    ])
    return LaunchDescription([
        DeclareLaunchArgument("gui", default_value="true", description="Show Gazebo."),
        DeclareLaunchArgument("rviz", default_value="true", description="Start RViz."),
        DeclareLaunchArgument("slam", default_value="false", description="Build a new map with SLAM Toolbox."),
        DeclareLaunchArgument("x_pose", default_value="-2.0", description="Spawn X in Gazebo (m)."),
        DeclareLaunchArgument("y_pose", default_value="-0.5", description="Spawn Y in Gazebo (m)."),
        GroupAction([
            AppendEnvironmentVariable("GZ_SIM_RESOURCE_PATH", models),
            AppendEnvironmentVariable("GZ_SIM_RESOURCE_PATH", textures),
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(str(bringup / "launch" / "bringup.launch.py")),
                launch_arguments={
                    **{name: LaunchConfiguration(name) for name in ("gui", "rviz", "x_pose", "y_pose")},
                    "world": str(gazebo / "worlds" / "house.world"),
                    "world_name": "house",
                    "slam": LaunchConfiguration("slam"),
                    "map": str(bringup / "maps" / "house_map.yaml"),
                }.items(),
            ),
        ]),
    ])
