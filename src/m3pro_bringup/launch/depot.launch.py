"""Launch Depot after preparing its cached Gazebo Fuel model."""
import subprocess

from ament_index_python.packages import get_package_prefix, get_package_share_path
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, LogInfo, OpaqueFunction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def start(context):
    gazebo_prefix = get_package_prefix("m3pro_gazebo")
    prepare = f"{gazebo_prefix}/lib/m3pro_gazebo/prepare_depot_world"
    try:
        world = subprocess.check_output([prepare], text=True).strip()
    except (OSError, subprocess.CalledProcessError) as error:
        raise RuntimeError("Depot preparation failed. Check curl, unzip and access to Gazebo Fuel.") from error

    bringup = get_package_share_path("m3pro_bringup")
    nav2 = get_package_share_path("nav2_bringup")
    return [
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(str(bringup / "launch" / "bringup.launch.py")),
            launch_arguments={
                "gui": LaunchConfiguration("gui"),
                "rviz": LaunchConfiguration("rviz"),
                "slam": LaunchConfiguration("slam"),
                "world": world,
                "world_name": "depot",
                "map": str(nav2 / "maps" / "depot.yaml"),
            }.items(),
        ),
    ]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument("gui", default_value="true", description="Show Gazebo."),
        DeclareLaunchArgument("rviz", default_value="true", description="Start RViz."),
        DeclareLaunchArgument("slam", default_value="false", description="Build a new map with SLAM Toolbox."),
        LogInfo(msg="Preparing Depot. The first launch downloads its model from Gazebo Fuel."),
        OpaqueFunction(function=start),
    ])
