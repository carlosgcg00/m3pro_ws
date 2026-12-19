"""Start Gazebo, the M3 Pro, the ROS bridge, and the manipulation controllers."""
from shlex import quote
from xml.etree import ElementTree as ET

from ament_index_python.packages import get_package_prefix, get_package_share_path
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, GroupAction, IncludeLaunchDescription, OpaqueFunction, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

from m3pro_description.model import robot_model, simulation_model


def start(context):
    gazebo = get_package_share_path("m3pro_gazebo")
    ros_gz = get_package_share_path("ros_gz_sim")
    robot = robot_model()
    description = ET.tostring(robot, encoding="unicode")
    sdf = simulation_model(robot, gazebo / "config" / "controllers.yaml")
    world = LaunchConfiguration("world").perform(context)
    world_name = LaunchConfiguration("world_name").perform(context)
    x_pose = LaunchConfiguration("x_pose").perform(context)
    y_pose = LaunchConfiguration("y_pose").perform(context)
    z_pose = LaunchConfiguration("z_pose").perform(context)
    yaw = LaunchConfiguration("yaw").perform(context)
    gui = LaunchConfiguration("gui").perform(context).lower() == "true"
    gui_mode = "" if gui else "-s --headless-rendering "
    gz_args = f"-r {gui_mode}{quote(world)}"

    return [
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(str(ros_gz / "launch" / "gz_sim.launch.py")),
            launch_arguments={"gz_args": gz_args, "on_exit_shutdown": "true"}.items(),
        ),
        Node(
            package="robot_state_publisher", executable="robot_state_publisher",
            parameters=[{"robot_description": ParameterValue(description, value_type=str), "use_sim_time": True}],
        ),
        Node(
            package="ros_gz_sim", executable="create", output="screen",
            arguments=[
                "-world", world_name, "-string", sdf, "-name", "m3pro",
                "-x", x_pose, "-y", y_pose, "-z", z_pose, "-Y", yaw,
            ],
        ),
        Node(
            package="ros_gz_bridge", executable="parameter_bridge",
            parameters=[{"config_file": str(gazebo / "config" / "bridge.yaml")}],
        ),
        Node(
            package="controller_manager", executable="spawner", output="screen",
            arguments=[
                "joint_state_broadcaster", "arm_controller", "gripper_controller",
                "--controller-manager-timeout", "45",
                "--switch-timeout", "20",
            ],
        ),
    ]


def generate_launch_description():
    default_world = get_package_share_path("m3pro_gazebo") / "worlds" / "demo_room.sdf"
    return LaunchDescription([
        DeclareLaunchArgument("gui", default_value="true", description="Show the Gazebo window."),
        DeclareLaunchArgument("world", default_value=str(default_world), description="Path to the world SDF."),
        DeclareLaunchArgument("world_name", default_value="demo_room", description="World name declared in the SDF."),
        DeclareLaunchArgument("x_pose", default_value="0.0", description="Spawn X in Gazebo (m)."),
        DeclareLaunchArgument("y_pose", default_value="0.0", description="Spawn Y in Gazebo (m)."),
        DeclareLaunchArgument("z_pose", default_value="0.01", description="Spawn Z in Gazebo (m)."),
        DeclareLaunchArgument("yaw", default_value="0.0", description="Spawn yaw in Gazebo (rad)."),
        GroupAction([
            SetEnvironmentVariable("M3PRO_INSTALL_PREFIX", get_package_prefix("m3pro_description")),
            OpaqueFunction(function=start),
        ]),
    ])
