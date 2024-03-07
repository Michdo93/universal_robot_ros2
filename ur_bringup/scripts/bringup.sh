#!/bin/bash

ros_galactic="/opt/ros/galactic/setup.bash"
ros2_ws="/home/theconstruct/ros2_ws/install/setup.bash"

source $ros_galactic
source $ros2_ws

ros2 launch ur_robot_driver arm_bringup.launch.xml &
sleep 2;
docker-compose up /home/theconstruct/catkin_ws/src/ros1_bridge_docker/docker-compose.yaml -d &
sleep 2;
python3 /home/theconstruct/Documents/ur3e_theconstruct/protective_stop_reset.py &
#sleep 2;
#ros2 launch ur_robot_driver camera_bringup.launch.xml &

