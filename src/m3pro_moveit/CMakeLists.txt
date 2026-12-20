cmake_minimum_required(VERSION 3.8)
project(m3pro_moveit)
find_package(ament_cmake REQUIRED)
find_package(ament_index_cpp REQUIRED)
find_package(pluginlib REQUIRED)
find_package(Qt5 REQUIRED COMPONENTS Widgets)
find_package(rviz_common REQUIRED)

add_library(m3pro_gripper_panel SHARED gripper_panel.cpp)
target_link_libraries(m3pro_gripper_panel PRIVATE
  ament_index_cpp::ament_index_cpp
  pluginlib::pluginlib
  Qt5::Widgets
  rviz_common::rviz_common
)
pluginlib_export_plugin_description_file(rviz_common gripper_panel.xml)

install(TARGETS m3pro_gripper_panel LIBRARY DESTINATION lib)
install(DIRECTORY config launch DESTINATION share/${PROJECT_NAME})
ament_package()
