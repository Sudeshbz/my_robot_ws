from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.actions import IncludeLaunchDescription

def generate_launch_description():
    map_yaml = PathJoinSubstitution([
        FindPackageShare('my_robot_description'), 'maps', 'my_map.yaml'
    ])

    nav2_params = PathJoinSubstitution([
        FindPackageShare('my_robot_description'), 'config', 'nav2_params.yaml'
    ])

    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='true'),

        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                PathJoinSubstitution([
                    FindPackageShare('nav2_bringup'), 'launch', 'bringup_launch.py'
                ])
            ),
            launch_arguments={
                'use_sim_time': 'true',
                'map': map_yaml,
                'params_file': nav2_params
            }.items()
        )
    ])
