"""Add MoveIt 2 to an already running M3 Pro simulation."""
from xml.etree import ElementTree as ET

from ament_index_python.packages import get_package_prefix, get_package_share_path
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, GroupAction, SetEnvironmentVariable
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
import yaml

from m3pro_description.model import robot_model


def generate_launch_description():
    config = get_package_share_path("m3pro_moveit") / "config"
    description = ET.tostring(robot_model(), encoding="unicode")
    params = yaml.safe_load((config / "moveit.yaml").read_text())
    params.update({
        "robot_description": ParameterValue(description, value_type=str),
        "robot_description_semantic": ParameterValue((config / "m3pro.srdf").read_text(), value_type=str),
        "use_sim_time": True,
    })
    processes = [
        SetEnvironmentVariable("M3PRO_INSTALL_PREFIX", get_package_prefix("m3pro_description")),
        Node(package="moveit_ros_move_group", executable="move_group", parameters=[params], output="screen"),
        Node(package="rviz2", executable="rviz2", name="moveit_rviz",
             arguments=["-d", str(config / "moveit.rviz")], parameters=[params],
             condition=IfCondition(LaunchConfiguration("rviz"))),
    ]
    return LaunchDescription([
        DeclareLaunchArgument("rviz", default_value="true", description="Start RViz for arm planning."),
        GroupAction(processes),
    ])
