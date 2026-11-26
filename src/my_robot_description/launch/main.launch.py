from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():
    pkg_name = 'my_robot_description'
    pkg_share = FindPackageShare(pkg_name)

    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([pkg_share, 'launch', 'gazebo.launch.py'])
        )
    )

    nav2_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([pkg_share, 'launch', 'nav2.launch.py'])
        )
    )

    rosbridge_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([pkg_share, 'launch', 'rosbridge.launch.py'])
        )
    )

    battery_publisher_node = Node(
        package='battery_monitor',
        executable='battery_publisher',
        name='battery_publisher_unique',
        output='screen'
    )

    return LaunchDescription([
        gazebo_launch,
        nav2_launch,
        rosbridge_launch,
        battery_publisher_node
    ])
