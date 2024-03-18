from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            #arguments = ['0.48', '0.33', '0.1', '3.14', '0.174533', '0', 'base_link', 'D435_link']
            arguments = ['-0.37', '-0.325', '0.34', '1.57', '1.197', '0', 'base_link', 'D435_link']
        ),
    ])
