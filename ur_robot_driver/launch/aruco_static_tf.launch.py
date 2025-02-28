from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            #arguments = ['0.51', '0.33', '0.1', '3.14', '0.174533', '0', 'base_link', 'camera_link']
            arguments = ['0.09', '0.0', '0.018', '0.0', '0.0', '0', 'rg2_gripper_base_link', 'aruco_link']
        ),
    ])
