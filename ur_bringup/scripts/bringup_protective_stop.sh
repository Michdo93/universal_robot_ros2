#!/bin/bash

ros_humble="/opt/ros/humble/setup.bash"
ros2_ws="/home/ros/ros2_ws/install/setup.bash"
export CYCLONEDDS_URI=file:///var/lib/theconstruct.rrl/cyclonedds.xml

source $ros_humble
source $ros2_ws

ros2 launch ur_robot_driver arm_bringup.launch.xml &
sleep 3
python3 /home/ros/ros2_ws/src/ur3e_theconstruct/play_program.py &
sleep 2
ros2 launch ur_robot_driver camera1_bringup.launch.xml &
