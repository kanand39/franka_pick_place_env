from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
    pkg_share = get_package_share_directory('franka_pick_place_env')
    world_path = os.path.join(pkg_share, 'worlds', 'franka_world.sdf')

    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            [os.path.join(
                get_package_share_directory('gazebo_ros'),
                'launch',
                'gazebo.launch.py'
            )]
        ),
        launch_arguments={'world': world_path}.items()
    )

    controller_node = Node(
        package='franka_pick_place_env',
        executable='high_level_controller',
        output='screen'
    )

    return LaunchDescription([
        gazebo_launch,
        controller_node
    ])