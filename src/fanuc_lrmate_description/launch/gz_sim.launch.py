# SPDX-FileCopyrightText: 2025-2026, FANUC America Corporation
# SPDX-FileCopyrightText: 2025-2026, FANUC CORPORATION
#
# SPDX-License-Identifier: Apache-2.0

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, AppendEnvironmentVariable
from launch.substitutions import (
    Command,
    FindExecutable,
    LaunchConfiguration,
    PathJoinSubstitution,
    PythonExpression,
)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    declared_arguments = [
        DeclareLaunchArgument(
            "robot_model",
            default_value="lrmate200id"
        )
    ]
    robot_model = LaunchConfiguration("robot_model")

    description_file = PathJoinSubstitution(
        [
            FindPackageShare("fanuc_lrmate_description"),
            "robot",
            PythonExpression(["'", robot_model, ".urdf.xacro'"]),
        ]
    )

    robot_description_content = Command(
        [
            PathJoinSubstitution([FindExecutable(name="xacro")]),
            " ",
            description_file,
        ]
    )

    rviz_file = os.path.join(
        get_package_share_directory("fanuc_lrmate_description"),
        "rviz",
        "view_lrmate.rviz",
    )

    # 1. Tell Gazebo where to look for model:// resources
    # We need the parent directory of the package share directory
    fanuc_pkg_share = get_package_share_directory("fanuc_lrmate_description")
    workspace_share_dir = os.path.dirname(fanuc_pkg_share)

    set_gz_resource_path = AppendEnvironmentVariable(
        name='GZ_SIM_RESOURCE_PATH',
        value=workspace_share_dir
    )

    # 2. Include Gazebo Simulator Launch
    pkg_ros_gz_sim = get_package_share_directory("ros_gz_sim")
    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_ros_gz_sim, "launch", "gz_sim.launch.py")
        ),
        # Launch with an empty world and run immediately (-r flag)
        launch_arguments={"gz_args": "empty.sdf -r"}.items(),
    )

    # 3. Bridge the Gazebo clock to ROS 2
    clock_bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        arguments=["/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock"],
        output="screen",
    )

    # 4. Spawn the model in Gazebo reading from the robot_description topic
    spawn_entity = Node(
        package="ros_gz_sim",
        executable="create",
        arguments=[
            "-name", robot_model,
            "-topic", "robot_description"
        ],
        output="screen",
    )

    # 5. Original nodes configured to use simulation time
    joint_state_publisher_node = Node(
        package="joint_state_publisher_gui",
        executable="joint_state_publisher_gui",
    )

    robot_state_publisher_node = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        output="both",
        parameters=[{
            "robot_description": robot_description_content,
            "use_sim_time": True
        }],
    )

    rviz_node = Node(
        package="rviz2",
        executable="rviz2",
        name="rviz2",
        output="both",
        arguments=["--display-config", rviz_file],
        parameters=[{"use_sim_time": True}],
    )

    nodes_to_start = [
        set_gz_resource_path,
        gz_sim,
        clock_bridge,
        joint_state_publisher_node,
        robot_state_publisher_node,
        rviz_node,
        spawn_entity,
    ]

    return LaunchDescription(declared_arguments + nodes_to_start)