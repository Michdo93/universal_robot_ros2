#!/usr/bin/env python3
# Copyright (c) 2025
#
# This launch file extends the UR3e MoveIt2 configuration to add path constraints
# that help avoid collisions with the OnRobot gripper cable.

import os
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    IncludeLaunchDescription,
    OpaqueFunction,
    RegisterEventHandler,
)
from launch.conditions import IfCondition, UnlessCondition
from launch.event_handlers import OnProcessStart
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import (
    Command,
    FindExecutable,
    LaunchConfiguration,
    PathJoinSubstitution,
)
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    # Declare arguments
    declared_arguments = []
    
    # UR specific arguments
    declared_arguments.append(
        DeclareLaunchArgument(
            "ur_type",
            default_value="ur3e",
            description="Type/series of used UR robot.",
            choices=["ur3", "ur3e", "ur5", "ur5e", "ur10", "ur10e", "ur16e"],
        )
    )
    
    declared_arguments.append(
        DeclareLaunchArgument(
            "use_fake_hardware",
            default_value="false",
            description="Indicate whether robot is running with fake hardware mirroring command to its states.",
        )
    )
    
    declared_arguments.append(
        DeclareLaunchArgument(
            "robot_ip",
            default_value="xxx.yyy.zzz.www",
            description="IP address by which the robot can be reached.",
        )
    )
    
    declared_arguments.append(
        DeclareLaunchArgument(
            "use_collision_object",
            default_value="true",
            description="Add collision object representing the cable to the planning scene.",
        )
    )
    
    declared_arguments.append(
        DeclareLaunchArgument(
            "use_path_constraints",
            default_value="true",
            description="Use path constraints to avoid the area where the cable is located.",
        )
    )
    
    declared_arguments.append(
        DeclareLaunchArgument(
            "safe_planning_configs",
            default_value=os.path.join(
                os.path.expanduser("~"), "temp_solutions/cable_safe_planning.yaml"
            ),
            description="Path to the YAML file with safe planning constraints.",
        )
    )
    
    declared_arguments.append(
        DeclareLaunchArgument(
            "launch_rviz",
            default_value="true",
            description="Launch RViz?",
        )
    )
    
    # Initialize arguments
    ur_type = LaunchConfiguration("ur_type")
    robot_ip = LaunchConfiguration("robot_ip")
    use_fake_hardware = LaunchConfiguration("use_fake_hardware")
    use_collision_object = LaunchConfiguration("use_collision_object")
    use_path_constraints = LaunchConfiguration("use_path_constraints")
    safe_planning_configs = LaunchConfiguration("safe_planning_configs")
    launch_rviz = LaunchConfiguration("launch_rviz")
    
    # Get package directories
    ur_moveit_config_pkg = get_package_share_directory("ur_moveit_config")
    
    # Include the base UR MoveIt2 launch file
    ur_moveit_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            [ur_moveit_config_pkg, "/launch/ur_moveit.launch.py"]
        ),
        launch_arguments={
            "ur_type": ur_type,
            "use_fake_hardware": use_fake_hardware,
            "robot_ip": robot_ip,
            "launch_rviz": launch_rviz,
        }.items(),
    )
    
    # Add the cable collision object node if requested
    cable_collision_node = Node(
        package="your_package",  # Replace with your actual package name
        executable="add_cable_collision.py",
        name="cable_collision_object",
        output="screen",
        condition=IfCondition(use_collision_object),
    )
    
    # Add the path constraints configuration node
    # This node will set path constraints in MoveIt2 to avoid the cable area
    constraint_config_node = Node(
        package="moveit_configs_utils",
        executable="ompl_constraint_config.py",  # Replace with actual executable name
        name="constraint_config",
        output="screen",
        parameters=[
            {"use_path_constraints": use_path_constraints},
            {"constraint_config_file": safe_planning_configs},
        ],
        condition=IfCondition(use_path_constraints),
    )
    
    # Create a node to add position constraints to avoid the cable area
    position_constraint_node = Node(
        package="your_package",  # Replace with your actual package name
        executable="add_position_constraints.py",  # You would need to create this script
        name="add_position_constraints",
        output="screen",
        parameters=[
            {"wrist_3_avoid_y_min": 0.02},  # Keep wrist_3 joint away from the side with the cable
            {"wrist_3_avoid_y_max": 0.06},  # Values would need to be adjusted based on your setup
            {"constraint_weight": 1.0},
        ],
        condition=IfCondition(use_path_constraints),
    )
    
    # Event handler to ensure the constraint node is launched after MoveIt
    constraint_event_handler = RegisterEventHandler(
        event_handler=OnProcessStart(
            target_action=ur_moveit_launch,
            on_start=[
                constraint_config_node,
                position_constraint_node,
            ],
        )
    )
    
    # Create a basic example configuration file for cable avoidance constraints if it doesn't exist
    # (This would normally be a separate installation step, but for demonstration purposes)
    example_config_content = """
# Sample constraint configuration for avoiding OnRobot cable collisions
moveit_constraints:
  wrist_constraints:
    # Avoid orienting the wrist in ways that would put the cable in harm's way
    orientation_constraints:
      - name: wrist_orient_constraint
        header:
          frame_id: base_link
        link_name: tool0
        orientation:
          x: 0.0
          y: 0.0
          z: 0.0
          w: 1.0
        absolute_x_axis_tolerance: 0.6  # Generous tolerance for most axes
        absolute_y_axis_tolerance: 0.2  # Limited tolerance in Y to avoid cable area
        absolute_z_axis_tolerance: 0.6
        weight: 1.0

  # Region to avoid (near the cable)
  position_constraints:
    - name: avoid_cable_region
      header:
        frame_id: tool0
      link_name: wrist_3_link
      target_point_offset:
        x: 0.0
        y: 0.0
        z: 0.0
      constraint_region:
        # Define a box region to avoid (adjust based on your setup)
        primitives:
          - type: 1  # BOX
            dimensions: [0.1, 0.05, 0.15]
        primitive_poses:
          - position:
              x: 0.05
              y: 0.03
              z: 0.05
            orientation:
              x: 0.0
              y: 0.0
              z: 0.0
              w: 1.0
      weight: 1.0
"""
    
    # Create a node to write the example config file if it doesn't exist
    write_config_node = Node(
        package="ros2run",
        executable="ros2run",
        name="write_config",
        output="screen",
        arguments=[
            "your_package",  # Replace with your actual package name
            "write_config.py",  # You would need to create this script
            safe_planning_configs,
            example_config_content
        ],
    )
    
    # Return the launch description
    return LaunchDescription(
        declared_arguments + [ur_moveit_launch, cable_collision_node, constraint_event_handler, write_config_node]
    )

