#!/usr/bin/env python3
"""
This script adds a collision object representing the OnRobot gripper cable to the
MoveIt2 planning scene. This allows motion planning to avoid collisions with the cable
without modifying the URDF.

Usage:
  ros2 run your_package add_cable_collision.py
  
Dependencies:
  - ros2
  - moveit2
  - geometry_msgs
  - shape_msgs
  - tf2_ros
"""

import rclpy
from rclpy.node import Node
from rclpy.duration import Duration
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy

import numpy as np
from moveit.planning_scene_interface import PlanningSceneInterface
from geometry_msgs.msg import Pose, Point, Quaternion, Vector3, TransformStamped
from shape_msgs.msg import SolidPrimitive
from moveit_msgs.msg import CollisionObject, AttachedCollisionObject, PlanningScene
from tf2_ros import StaticTransformBroadcaster, TransformException
from tf2_ros.buffer import Buffer
from tf2_ros.transform_listener import TransformListener


class CableCollisionObject(Node):
    """Node that adds a cable collision object to the planning scene."""

    def __init__(self):
        super().__init__('cable_collision_object')
        
        # Create QoS profile for reliable publishing
        qos_profile = QoSProfile(
            reliability=ReliabilityPolicy.RELIABLE,
            history=HistoryPolicy.KEEP_LAST,
            depth=1
        )
        
        # Create planning scene interface
        self.planning_scene_interface = PlanningSceneInterface()
        
        # Create a publisher for the planning scene
        self.planning_scene_publisher = self.create_publisher(
            PlanningScene,
            '/planning_scene',
            qos_profile
        )
        
        # Create a transform broadcaster for visualization
        self.broadcaster = StaticTransformBroadcaster(self)
        
        # Create TF buffer and listener
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        
        # Allow time for connections to establish
        self.get_logger().info('Waiting for connections...')
        self.timer = self.create_timer(1.0, self.initialize_cable)
        
        self.is_initialized = False
        self.get_logger().info('Cable collision object node initialized')

    def initialize_cable(self):
        """Initialize the cable collision object after waiting for connections."""
        if self.is_initialized:
            return
            
        try:
            # Try to get the transform from base_link to tool0
            # This ensures we have connectivity to the TF tree
            self.tf_buffer.lookup_transform('base_link', 'tool0', rclpy.time.Time())
            
            # Add the cable collision object
            self.add_cable_collision_object()
            
            # Cancel the timer
            self.timer.cancel()
            self.is_initialized = True
            
            # Update the planning scene periodically (e.g., in case the robot moves)
            self.create_timer(1.0, self.update_planning_scene)
            
            self.get_logger().info('Cable collision object added to planning scene')
        except TransformException:
            self.get_logger().info('Waiting for transform from base_link to tool0...')

    def add_cable_collision_object(self):
        """Add the cable collision object to the planning scene."""
        # Create a collision object for the cable
        cable_collision_object = CollisionObject()
        cable_collision_object.header.frame_id = "tool0"  # Attach to the tool frame
        cable_collision_object.id = "onrobot_cable"
        
        # Add segments to represent the cable
        
        # 1. Cable connector at the gripper
        connector = SolidPrimitive()
        connector.type = SolidPrimitive.CYLINDER
        connector.dimensions = [0.025, 0.012]  # height, radius
        
        connector_pose = Pose()
        connector_pose.position.x = 0.0
        connector_pose.position.y = 0.025  # Offset from center of tool
        connector_pose.position.z = 0.01
        connector_pose.orientation.x = 0.0
        connector_pose.orientation.y = 0.7071068
        connector_pose.orientation.z = 0.0
        connector_pose.orientation.w = 0.7071068  # 90-degree rotation around Y
        
        cable_collision_object.primitives.append(connector)
        cable_collision_object.primitive_poses.append(connector_pose)
        
        # 2. First cable segment (straight out from gripper)
        segment1 = SolidPrimitive()
        segment1.type = SolidPrimitive.CYLINDER
        segment1.dimensions = [0.1, 0.01]  # length, radius
        
        segment1_pose = Pose()
        segment1_pose.position.x = 0.0
        segment1_pose.position.y = 0.025
        segment1_pose.position.z = 0.06  # Half of the length
        segment1_pose.orientation.w = 1.0
        
        cable_collision_object.primitives.append(segment1)
        cable_collision_object.primitive_poses.append(segment1_pose)
        
        # 3. Second cable segment (curved/bent part)
        segment2 = SolidPrimitive()
        segment2.type = SolidPrimitive.CYLINDER
        segment2.dimensions = [0.1, 0.01]  # length, radius
        
        segment2_pose = Pose()
        segment2_pose.position.x = 0.05  # Half of the length
        segment2_pose.position.y = 0.025
        segment2_pose.position.z = 0.11
        segment2_pose.orientation.x = 0.0
        segment2_pose.orientation.y = 0.7071068
        segment2_pose.orientation.z = 0.0
        segment2_pose.orientation.w = 0.7071068  # 90-degree rotation around Y
        
        cable_collision_object.primitives.append(segment2)
        cable_collision_object.primitive_poses.append(segment2_pose)
        
        # Add the collision object to the planning scene
        self.planning_scene_interface.add_object(cable_collision_object)
        
        # Broadcast a TF frame for visualization purposes
        transform = TransformStamped()
        transform.header.stamp = self.get_clock().now().to_msg()
        transform.header.frame_id = "tool0"
        transform.child_frame_id = "cable_visual"
        transform.transform.translation.x = 0.0
        transform.transform.translation.y = 0.025
        transform.transform.translation.z = 0.0
        transform.transform.rotation.w = 1.0
        
        self.broadcaster.sendTransform(transform)

    def update_planning_scene(self):
        """Update the planning scene periodically (useful if the object needs to move)."""
        # For a static cable attached to the tool, no update is needed as the TF takes care of it
        # This method could be expanded to adjust the cable model dynamically based on robot state
        pass


def main():
    """Main function."""
    rclpy.init()
    node = CableCollisionObject()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        # Clean up
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()

