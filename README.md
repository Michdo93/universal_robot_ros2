export GAZEBO_MODEL_PATH=$GAZEBO_MODEL_PATH:/home/user/ros2_ws/src/robotiq_85_gripper


# Install

sudo apt install ros-humble-grasping-msgs
sudo apt install ros-humble-position-controllers
sudo apt install ros-humble-ros2-controllers
sudo apt install ros-humble-moveit
sudo apt install ros-humble-ompl*
git clone --depth 1 https://bitbucket.org/theconstructcore/universal_robot_ros2.git \


# Launches
cd start_scripts
launch_ur3e_empty_v2_relaunch.sh


# Test Moveit pacakge ( gripper wont move )
launch_ur3e_empty_v2.sh
ros2 launch test_moveit_config move_group.launch.py
ros2 launch test_moveit_config moveit_rviz.launch.py


