#!/bin/bash

# This script launches realsense2_camera node and
# static transform between base_link and camera_link

source /home/theconstruct/ros2_ws/install/setup.bash
ROS_DOMAIN_ID=1 ros2 launch ur_robot_driver camera_bringup.launch.xml

