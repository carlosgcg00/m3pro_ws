"""Generate the ROS robot description and Gazebo's simulation model."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

from ament_index_python.packages import get_package_share_path

ARM_JOINTS = ("arm1_Joint", "arm2_Joint", "arm3_Joint", "arm4_Joiint", "arm5_Joint")
GRIPPER_JOINTS = {
    "rlink1_Joint": 1.0,
    "rlink2_Joint": 1.0,
    "llink1_Joint": 1.0,
    "llink2_Joint": -1.0,
    "rlink3_Joint": -1.0,
    "llink3_Joint": 1.0,
}
# Keep the opening preset inside the travel range. Closing from the zero
# mechanical stop stalled in the reference Gazebo physics engine.
GRIPPER_OPEN_POSITION = -0.15
GRIPPER_CLOSED_POSITION = -1.0
GRIPPER_INITIAL_POSITION = -0.45
WHEELS = {
    "front_left": ("lwheel1", "1 -1 0"),
    "front_right": ("rwheel1", "1 1 0"),
    "back_left": ("lwheel2", "1 1 0"),
    "back_right": ("rwheel2", "1 -1 0"),
}
VISUAL_COLORS = {
    "base_link": ("graphite_chassis", "0.19 0.21 0.23 1"),
    "arm_base_Link": ("machined_aluminium", "0.54 0.56 0.58 1"),
    "arm1": ("machined_aluminium", "0.54 0.56 0.58 1"),
    "arm2": ("brushed_aluminium", "0.67 0.69 0.71 1"),
    "arm3": ("brushed_aluminium", "0.67 0.69 0.71 1"),
    "arm4": ("brushed_aluminium", "0.67 0.69 0.71 1"),
    "arm5": ("servo_housing", "0.13 0.14 0.15 1"),
    "Gripping": ("gripper_body", "0.10 0.11 0.12 1"),
    "llink1": ("gripper_linkage", "0.14 0.15 0.16 1"),
    "llink2": ("gripper_fingers", "0.18 0.19 0.20 1"),
    "llink3": ("gripper_linkage", "0.14 0.15 0.16 1"),
    "rlink1": ("gripper_linkage", "0.14 0.15 0.16 1"),
    "rlink2": ("gripper_fingers", "0.18 0.19 0.20 1"),
    "rlink3": ("gripper_linkage", "0.14 0.15 0.16 1"),
    "DCW2": ("depth_camera_housing", "0.075 0.085 0.095 1"),
    **{wheel: ("wheel_rubber", "0.085 0.09 0.10 1") for wheel, _ in WHEELS.values()},
}
GZ_NAMESPACE = "http://gazebosim.org/schemas"
CAMERA_LINK = "DCW2"
# The lens faces +X on the camera housing. Place the origin in front of the mesh.
CAMERA_POSITION = "0.014 0 0"
CAMERA_OPTICAL_FRAME = "m3pro_camera_optical_frame"


def robot_model():
    share = get_package_share_path("m3pro_description")
    robot = ET.parse(share / "urdf" / "M3Pro.urdf").getroot()
    # Retain the CAD frame and inertia while omitting the extra front camera housing.
    front_camera = robot.find("link[@name='Camera']")
    for geometry in front_camera.findall("visual") + front_camera.findall("collision"):
        front_camera.remove(geometry)
    for link in robot.findall("link"):
        for element in link.findall("visual") + link.findall("collision"):
            if element.find("geometry/*") is None:
                link.remove(element)
        color = VISUAL_COLORS.get(link.attrib["name"])
        if color is not None:
            name, rgba = color
            for visual in link.findall("visual"):
                material = visual.find("material")
                if material is None:
                    material = ET.SubElement(visual, "material")
                material.set("name", name)
                color_element = material.find("color")
                if color_element is None:
                    color_element = ET.SubElement(material, "color")
                color_element.set("rgba", rgba)
    for mesh in robot.findall(".//mesh"):
        mesh.set("filename", f"package://m3pro_description/meshes/{Path(mesh.attrib['filename']).name}")
    for wheel, _ in WHEELS.values():
        joint = robot.find(f"joint[@name='{wheel}_Joint']")
        joint.set("type", "continuous")
        joint.find("axis").set("xyz", "0 0 1" if wheel.startswith("r") else "0 0 -1")
        joint.find("limit").attrib.update(effort="10", velocity="25")

    # The demo uses a central 360-degree scan. The vendor sensor frames are preserved.
    ET.SubElement(robot, "link", name="sim_laser")
    laser = ET.SubElement(robot, "joint", name="sim_laser_joint", type="fixed")
    ET.SubElement(laser, "origin", xyz="0 0 0.16")
    ET.SubElement(laser, "parent", link="base_footprint")
    ET.SubElement(laser, "child", link="sim_laser")

    # Command the vendor's linkage ratios through one trajectory in Gazebo.
    # The reference physics engine does not create the URDF mimic constraints.
    gripper_limit = robot.find("joint[@name='rlink1_Joint']/limit")
    gripper_travel = float(gripper_limit.attrib["lower"])
    for joint_name, multiplier in GRIPPER_JOINTS.items():
        joint = robot.find(f"joint[@name='{joint_name}']")
        mimic = joint.find("mimic")
        if mimic is not None:
            joint.remove(mimic)
            joint.set("type", "revolute")
            lower, upper = sorted((gripper_travel * multiplier, 0.0))
            ET.SubElement(
                joint, "limit", lower=str(lower), upper=str(upper),
                effort=gripper_limit.attrib["effort"], velocity=gripper_limit.attrib["velocity"],
            )
    robot.find("joint[@name='Camera_Joint']").set("type", "fixed")
    ET.SubElement(robot, "link", name=CAMERA_OPTICAL_FRAME)
    optical_joint = ET.SubElement(robot, "joint", name="m3pro_camera_optical_joint", type="fixed")
    ET.SubElement(optical_joint, "origin", xyz=CAMERA_POSITION, rpy="-1.57079632679 0 -1.57079632679")
    ET.SubElement(optical_joint, "parent", link=CAMERA_LINK)
    ET.SubElement(optical_joint, "child", link=CAMERA_OPTICAL_FRAME)
    add_control_interfaces(robot)
    return robot


def add_control_interfaces(model):
    control = ET.SubElement(model, "ros2_control", name="GazeboSimSystem", type="system")
    ET.SubElement(ET.SubElement(control, "hardware"), "plugin").text = "gz_ros2_control/GazeboSimSystem"
    for joint_name in (*ARM_JOINTS, *GRIPPER_JOINTS):
        joint = ET.SubElement(control, "joint", name=joint_name)
        command = ET.SubElement(joint, "command_interface", name="position")
        limit = model.find(f"joint[@name='{joint_name}']/limit")
        for bound, name in (("lower", "min"), ("upper", "max")):
            ET.SubElement(command, "param", name=name).text = limit.attrib[bound]
        position = ET.SubElement(joint, "state_interface", name="position")
        if joint_name in GRIPPER_JOINTS:
            angle = GRIPPER_INITIAL_POSITION * GRIPPER_JOINTS[joint_name]
            ET.SubElement(position, "param", name="initial_value").text = str(angle)
        ET.SubElement(joint, "state_interface", name="velocity")
    for wheel, _ in WHEELS.values():
        joint = ET.SubElement(control, "joint", name=f"{wheel}_Joint")
        ET.SubElement(joint, "state_interface", name="position")
        ET.SubElement(joint, "state_interface", name="velocity")


def plugin(model, filename, name, parameters):
    element = ET.SubElement(model, "plugin", filename=filename, name=name)
    for key, value in parameters.items():
        ET.SubElement(element, key).text = value


def simulation_model(robot, controller_config):
    share = get_package_share_path("m3pro_description")
    for mesh in robot.findall(".//mesh"):
        mesh.set("filename", (share / "meshes" / Path(mesh.attrib["filename"]).name).as_uri())

    camera_mount = ET.SubElement(robot, "gazebo", reference=CAMERA_LINK)
    camera_mount.append(ET.fromstring(f"""
    <sensor name="wrist_rgbd" type="rgbd_camera">
      <pose>{CAMERA_POSITION} 0 0 0</pose>
      <topic>/m3pro/camera</topic>
      <always_on>true</always_on>
      <update_rate>10</update_rate>
      <camera>
        <camera_info_topic>/m3pro/camera/camera_info</camera_info_topic>
        <optical_frame_id>{CAMERA_OPTICAL_FRAME}</optical_frame_id>
        <horizontal_fov>1.45</horizontal_fov>
        <image><width>640</width><height>400</height><format>R8G8B8</format></image>
        <clip><near>0.15</near><far>5.0</far></clip>
      </camera>
    </sensor>
    """))

    with TemporaryDirectory() as directory:
        urdf = Path(directory) / "robot.urdf"
        ET.ElementTree(robot).write(urdf, encoding="utf-8")
        data = subprocess.run(["gz", "sdf", "-p", str(urdf)], check=True, stdout=subprocess.PIPE)

    sdf = ET.fromstring(data.stdout)
    model = sdf.find("model")
    model.set("name", "m3pro")
    ET.register_namespace("gz", GZ_NAMESPACE)
    wheels = {}
    for corner, (wheel, traction_direction) in WHEELS.items():
        wheels[f"{corner}_joint"] = f"{wheel}_Joint"
        link = model.find(f"link[@name='{wheel}']")
        for collision in link.findall("collision"):
            link.remove(collision)
        collision = ET.SubElement(link, "collision", name=f"{wheel}_contact")
        geometry = ET.SubElement(collision, "geometry")
        ET.SubElement(ET.SubElement(geometry, "sphere"), "radius").text = "0.04"
        friction = ET.SubElement(ET.SubElement(collision, "surface"), "friction")
        ode = ET.SubElement(friction, "ode")
        ET.SubElement(ode, "mu").text = "1.0"
        ET.SubElement(ode, "mu2").text = "0.0"
        ET.SubElement(ode, "fdir1", {f"{{{GZ_NAMESPACE}}}expressed_in": "base_footprint"}).text = traction_direction

    plugin(model, "gz-sim-mecanum-drive-system", "gz::sim::systems::MecanumDrive", {
        **wheels,
        "wheel_radius": "0.04", "wheelbase": "0.159", "wheel_separation": "0.1955",
        "min_acceleration": "-0.7", "max_acceleration": "0.7",
        "frame_id": "odom", "child_frame_id": "base_footprint",
    })
    plugin(model, "gz_ros2_control-system", "gz_ros2_control::GazeboSimROS2ControlPlugin", {
        "parameters": str(controller_config),
    })

    base = model.find("link[@name='base_footprint']")
    lidar = ET.fromstring("""
    <sensor name="navigation_laser" type="gpu_lidar">
      <pose>0 0 0.16 0 0 0</pose>
      <gz_frame_id>sim_laser</gz_frame_id>
      <topic>/m3pro/scan</topic>
      <always_on>true</always_on>
      <update_rate>10</update_rate>
      <lidar>
        <scan><horizontal><samples>360</samples><resolution>1</resolution>
        <min_angle>-3.14159265</min_angle><max_angle>3.14159265</max_angle>
        </horizontal></scan>
        <range><min>0.22</min><max>8.0</max><resolution>0.01</resolution></range>
      </lidar>
    </sensor>
    """)
    base.append(lidar)
    return ET.tostring(sdf, encoding="unicode")
