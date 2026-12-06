"""Session 4 - Gazebo + TurtleBot3 + our stop_before_wall node, in ONE command.

ros2 launch launch_params tb3_stop.launch.py stop_distance:=0.4
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    tb3_launch = os.path.join(get_package_share_directory('turtlebot3_gazebo'),
                              'launch', 'turtlebot3_world.launch.py')
    stop_distance = LaunchConfiguration('stop_distance')

    return LaunchDescription([
        DeclareLaunchArgument('stop_distance', default_value='0.5'),
        IncludeLaunchDescription(PythonLaunchDescriptionSource(tb3_launch)),
        # give Gazebo a few seconds to spawn the robot before we drive
        TimerAction(period=8.0, actions=[
            Node(
                package='tb3_basics', executable='stop_before_wall',
                parameters=[{'stop_distance': stop_distance, 'use_sim_time': True}],
                output='screen',
            ),
        ]),
    ])
