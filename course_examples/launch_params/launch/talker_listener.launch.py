"""Session 4 - start a talker and a listener together.

ros2 launch launch_params talker_listener.launch.py
ros2 launch launch_params talker_listener.launch.py rate_hz:=5.0
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    params_file = os.path.join(get_package_share_directory('launch_params'), 'config', 'talker.yaml')
    rate = LaunchConfiguration('rate_hz')

    return LaunchDescription([
        DeclareLaunchArgument('rate_hz', default_value='1.0', description='Messages per second'),
        Node(
            package='launch_params', executable='param_talker', name='param_talker',
            parameters=[params_file, {'rate_hz': rate}],     # later entries override earlier ones
            remappings=[('chatter', '/dclab/chat')],
            output='screen',
        ),
        Node(
            package='launch_params', executable='echo_listener', name='echo_listener',
            remappings=[('chatter', '/dclab/chat')],
            output='screen',
        ),
    ])
