"""Run the simulation with Nav2 and optional MoveIt 2."""
from ament_index_python.packages import get_package_prefix, get_package_share_path
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, GroupAction, IncludeLaunchDescription, SetEnvironmentVariable
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import EqualsSubstitution, IfElseSubstitution, LaunchConfiguration, PythonExpression
from launch.substitutions import PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from nav2_common.launch import RewrittenYaml


def generate_launch_description():
    local = get_package_share_path("m3pro_bringup")
    gazebo = get_package_share_path("m3pro_gazebo")
    nav2 = get_package_share_path("nav2_bringup")
    drive_style = LaunchConfiguration("drive_style")
    params_file = LaunchConfiguration("params_file")
    motion_model = IfElseSubstitution(EqualsSubstitution(drive_style, "diff_drive"), "DiffDrive", "Omni")
    nav2_params = IfElseSubstitution(
        EqualsSubstitution(drive_style, "configured"),
        params_file,
        RewrittenYaml(
            source_file=params_file,
            param_rewrites={"controller_server.ros__parameters.FollowPath.motion_model": motion_model},
        ),
    )
    arguments = [
        DeclareLaunchArgument("gui", default_value="true", description="Show the Gazebo window."),
        DeclareLaunchArgument("rviz", default_value="true", description="Start RViz for navigation."),
        DeclareLaunchArgument(
            "moveit_rviz", default_value="false", description="Start MoveIt 2 and its arm-planning RViz window.",
        ),
        DeclareLaunchArgument(
            "rviz_config", default_value=str(local / "rviz" / "navigation.rviz"),
            description="Path to the RViz configuration file.",
        ),
        DeclareLaunchArgument(
            "slam", default_value="false", choices=["true", "false", "True", "False"],
            description="Build a map with SLAM Toolbox.",
        ),
        DeclareLaunchArgument(
            "map", default_value=str(local / "maps" / "demo_room.yaml"),
            description="Absolute path to the occupancy map YAML used for localization.",
        ),
        DeclareLaunchArgument(
            "params_file", default_value=str(local / "config" / "nav2.yaml"),
            description="Path to the Nav2 and localization or SLAM parameters.",
        ),
        DeclareLaunchArgument(
            "drive_style", default_value="configured", choices=["configured", "omni", "diff_drive"],
            description="MPPI drive style. 'configured' uses params_file (omni in the bundled config).",
        ),
        DeclareLaunchArgument(
            "world", default_value=str(gazebo / "worlds" / "demo_room.sdf"),
            description="Path to the Gazebo world SDF.",
        ),
        DeclareLaunchArgument("world_name", default_value="demo_room", description="World name declared in the SDF."),
        DeclareLaunchArgument("x_pose", default_value="0.0", description="Spawn X in Gazebo (m)."),
        DeclareLaunchArgument("y_pose", default_value="0.0", description="Spawn Y in Gazebo (m)."),
        DeclareLaunchArgument("z_pose", default_value="0.01", description="Spawn Z in Gazebo (m)."),
        DeclareLaunchArgument("yaw", default_value="0.0", description="Spawn yaw in Gazebo (rad)."),
    ]
    processes = [
        SetEnvironmentVariable("M3PRO_INSTALL_PREFIX", get_package_prefix("m3pro_description")),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(str(gazebo / "launch" / "simulation.launch.py")),
            launch_arguments={
                key: LaunchConfiguration(key)
                for key in ("gui", "world", "world_name", "x_pose", "y_pose", "z_pose", "yaw")
            }.items(),
        ),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(str(nav2 / "launch" / "bringup_launch.py")),
            launch_arguments={
                "slam": PythonExpression(["'", LaunchConfiguration("slam"), "'.lower() == 'true'"]),
                "map": LaunchConfiguration("map"),
                "params_file": nav2_params, "use_sim_time": "true",
                "use_composition": "False", "autostart": "true",
            }.items(),
        ),
        Node(
            package="rviz2", executable="rviz2", name="rviz2",
            arguments=["-d", LaunchConfiguration("rviz_config")],
            parameters=[{"use_sim_time": True}],
            condition=IfCondition(LaunchConfiguration("rviz")),
        ),
        GroupAction(
            condition=IfCondition(LaunchConfiguration("moveit_rviz")),
            actions=[
                IncludeLaunchDescription(
                    PythonLaunchDescriptionSource(
                        PathJoinSubstitution([FindPackageShare("m3pro_moveit"), "launch", "arm.launch.py"])
                    ),
                    launch_arguments={"rviz": "true"}.items(),
                ),
            ],
        ),
    ]
    return LaunchDescription([*arguments, GroupAction(processes)])
