from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch.substitutions import Command, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare
from ament_index_python.packages import get_package_share_directory

import os


def generate_launch_description():
    pkg_share = get_package_share_directory('franka_pick_place_env')
    world_path = os.path.join(pkg_share, 'worlds', 'franka_world.sdf')

    # 1) Gazebo with our world
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            [os.path.join(
                get_package_share_directory('gazebo_ros'),
                'launch',
                'gazebo.launch.py'
            )]
        ),
        launch_arguments={'world': world_path}.items()
    )

    # 2) robot_description from xacro
    panda_xacro = PathJoinSubstitution([
        FindPackageShare('franka_pick_place_env'),
        'urdf',
        'panda_with_wrist_camera.urdf.xacro'
    ])

    robot_description_content = Command(['xacro', ' ', panda_xacro])
    robot_description = {'robot_description': robot_description_content}

    # 3) Robot state publisher
    rsp_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[robot_description]
    )

    # 4) Spawn the robot into Gazebo
    spawn_robot = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=[
            '-topic', 'robot_description',
            '-entity', 'franka_panda',
            '-x', '0.0', '-y', '0.0', '-z', '0.0'
        ],
        output='screen'
    )

    # 5) High-level controller node (your action space)
    controller_node = Node(
        package='franka_pick_place_env',
        executable='high_level_controller',
        output='screen'
    )

    return LaunchDescription([
        gazebo,
        rsp_node,
        spawn_robot,
        controller_node,
    ])