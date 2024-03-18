#!/bin/bash

ros_galactic="/opt/ros/galactic/setup.bash"
ros2_ws="/home/theconstruct/ros2_ws/install/setup.bash"
export CYCLONEDDS_URI=file:///var/lib/theconstruct.rrl/cyclonedds.xml

source $ros_galactic
source $ros2_ws

ros2 launch ur_robot_driver arm_bringup.launch.xml &
sleep 3;
docker-compose -f /home/theconstruct/catkin_ws/src/ros1_bridge_docker/docker-compose.yaml up &
sleep 5;
python3 /home/theconstruct/Documents/ur3e_theconstruct/play_program.py &
#python3 /home/theconstruct/Documents/ur3e_theconstruct/protective_stop_reset.py &
sleep 2;
#ros2 launch ur_robot_driver camera_bringup.launch.xml &
#ros2 launch ur_robot_driver camera1_bringup.launch.xml &
ros2 launch ur_robot_driver camera2_bringup.launch.xml & 

