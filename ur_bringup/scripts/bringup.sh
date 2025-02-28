#!/bin/bash

ros_galactic="/opt/ros/galactic/setup.bash"
ros2_ws="/home/theconstruct/ros2_ws/install/setup.bash"
export CYCLONEDDS_URI=file:///var/lib/theconstruct.rrl/cyclonedds.xml

source $ros_galactic
source $ros2_ws

ros2 launch ur_robot_driver arm_bringup.launch.xml &
sleep 3;
docker compose -f /home/theconstruct/catkin_ws/src/ros1_bridge_docker/docker-compose.yaml up -d &
sleep 5;
python3 /home/theconstruct/Documents/ur3e_theconstruct/play_program.py &
sleep 2;
python3 /home/theconstruct/Documents/ur3e_theconstruct/protective_stop_reset.py &
sleep 2;
/home/theconstruct/git-repo/zenoh-pointcloud/init/zenoh_pointcloud_local_starbots_ur3e.sh &
sleep 2;
ROS_DOMAIN_ID=1 ros2 launch ur_robot_driver camera1_bringup.launch.xml &

