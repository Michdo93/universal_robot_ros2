# Avoiding OnRobot Gripper Cable Collisions with UR3e and MoveIt2

## Problem Description

The UR3e robot with an OnRobot gripper has an issue where the URDF model doesn't include the gripper cable. This causes motion planning to generate trajectories that can collide with the cable, sometimes disconnecting it and causing hardware failures.

![Cable Collision Problem](https://example.com/cable_collision_illustration.png)

## Solution Overview

We've provided several different approaches to solve this issue, each with its own advantages and disadvantages:

1. **URDF Cable Model Extension**: Adding a simplified model of the cable to the robot URDF
2. **Dynamic Collision Objects**: Adding the cable as a collision object in the MoveIt2 planning scene
3. **Path Constraints**: Using MoveIt2 path constraints to avoid motions that might hit the cable
4. **Combined Approach**: Using a combination of the above techniques for maximum safety

## Detailed Solutions

### 1. URDF Cable Model Extension

**File**: `cable_urdf_extension.urdf.xacro`

This solution extends the existing UR3e URDF by adding collision geometries that represent the cable. The cable is modeled as a series of connected cylinders or a simplified box shape.

#### Implementation:

1. Copy the provided `cable_urdf_extension.urdf.xacro` to your robot's URDF directory
2. Include this file in your robot's main URDF/XACRO file
3. Add the cable macro with appropriate parameters:
   ```xml
   <xacro:include filename="$(find your_package)/urdf/cable_urdf_extension.urdf.xacro"/>
   <xacro:onrobot_cable_extension prefix="${prefix}" parent_link="${prefix}tool0"/>
   ```

#### Pros:
- **Always Active**: The cable is always part of the robot model, so all planning will avoid it
- **Persistent**: Once set up, it works for all future planning queries without extra code
- **Visualizable**: The cable is visible in visualization tools like RViz

#### Cons:
- **Requires URDF Modification**: You need to modify your robot URDF files
- **May Require Recalibration**: The cable position must be accurately modeled
- **Static Model**: Doesn't adapt if the cable moves or shifts position
- **Potential Overconstraint**: May unnecessarily restrict robot motion if the geometry is too conservative

### 2. Dynamic Collision Objects

**File**: `add_cable_collision.py`

This solution adds the cable as a collision object in the MoveIt2 planning scene at runtime. The cable is represented as a set of geometric primitives (cylinders, boxes) positioned relative to the robot's tool frame.

#### Implementation:

1. Copy the provided `add_cable_collision.py` script to your ROS 2 package
2. Add it as an executable in your package's `setup.py` or `CMakeLists.txt`
3. Launch the script alongside your MoveIt2 planning:
   ```bash
   ros2 run your_package add_cable_collision.py
   ```

#### Pros:
- **No URDF Modification**: Works with the standard robot URDF
- **Dynamic Updates**: Can update the cable position based on robot state or other sensors
- **Easily Adjustable**: Can be modified without rebuilding packages
- **On-Demand Activation**: Can be enabled/disabled as needed

#### Cons:
- **Requires Extra Process**: Needs an additional node to be running
- **Potential Timing Issues**: The collision object must be added before planning occurs
- **Manual Tuning Required**: Positions and sizes need careful adjustment

### 3. Path Constraints

**File**: `safe_motion_planning.launch.py`

This solution uses MoveIt2 path constraints to restrict motion planning to avoid the area where the cable is located. It defines orientation and position constraints that prevent the robot from moving in ways that would risk collision with the cable.

#### Implementation:

1. Copy the provided `safe_motion_planning.launch.py` to your ROS 2 package
2. Use this launch file instead of the standard MoveIt launch file:
   ```bash
   ros2 launch your_package safe_motion_planning.launch.py robot_ip:=192.168.1.100
   ```

#### Pros:
- **No Geometry Modeling Required**: Works by restricting motion rather than modeling the cable
- **Can Be Less Restrictive**: Allows movement that's inherently safe without detailed collision checking
- **Multiple Constraint Types**: Can combine position, orientation, and joint constraints
- **Configurable at Runtime**: Constraints can be adjusted without restarting

#### Cons:
- **May Overconstraint Movement**: Can restrict valid motions if constraints are too conservative
- **More Complex Setup**: Requires understanding MoveIt2 constraints system
- **Potential Performance Impact**: Additional constraints can slow down planning

### 4. Combined Approach (Recommended)

For maximum reliability, we recommend combining these approaches:

1. Use the URDF extension for core safety and visualization
2. Add the dynamic collision objects for flexible updates
3. Use path constraints to prevent problematic orientations

## Installation and Usage

### Prerequisites

- ROS 2 (Humble or newer)
- MoveIt2
- Universal Robot ROS 2 Driver

### Setup Instructions

1. Clone your Universal Robot ROS 2 workspace
2. Copy the solution files to your custom packages:
   ```bash
   cp ~/temp_solutions/cable_urdf_extension.urdf.xacro <your_pkg>/urdf/
   cp ~/temp_solutions/add_cable_collision.py <your_pkg>/scripts/
   cp ~/temp_solutions/safe_motion_planning.launch.py <your_pkg>/launch/
   ```

3. Build your workspace:
   ```bash
   cd <your_workspace>
   colcon build --packages-select <your_pkg>
   ```

4. Choose and implement the solution that best fits your needs

## Customizing for Your Setup

Each solution needs to be customized for your specific robot setup:

1. **URDF Extension**: Adjust the cable dimensions and attachment points
2. **Collision Objects**: Modify the primitive shapes and their positions
3. **Path Constraints**: Tune the constraint regions and tolerances

## Troubleshooting

If you still experience cable collisions:

1. Use RViz to visualize the collision geometries and constraints
2. Make the collision geometries larger/more conservative
3. Reduce planning speed to ensure the robot follows the planned path accurately
4. Consider physical cable management solutions (cable ties, protective sleeves)

## Contributing

Feel free to improve these solutions and submit pull requests with your enhancements.

## License

These solutions are provided under the Apache 2.0 license.

