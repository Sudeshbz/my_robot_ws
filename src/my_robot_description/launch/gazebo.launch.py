from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import PathJoinSubstitution, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch.conditions import IfCondition
import xacro
import os
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    # Paket ve dosya yolları
    pkg_name = 'my_robot_description'
    pkg_share = get_package_share_directory(pkg_name)

    # Launch konfigürasyonları
    use_sim = LaunchConfiguration('use_sim', default='true')

    # 1. URDF İşleme
    xacro_file = os.path.join(pkg_share, 'urdf', 'my_robot.urdf.xacro')
    if not os.path.exists(xacro_file):
        raise RuntimeError(f"URDF file not found: {xacro_file}")
    try:
        robot_description = xacro.process_file(xacro_file).toxml()
    except Exception as e:
        raise RuntimeError(f"Failed to process URDF file {xacro_file}: {str(e)}")

    # 2. Gazebo Başlatma
    gazebo_launch_file = os.path.join(
        get_package_share_directory('gazebo_ros'), 'launch', 'gazebo.launch.py'
    )
    if not os.path.exists(gazebo_launch_file):
        raise RuntimeError(f"Gazebo launch file not found: {gazebo_launch_file}")

    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([gazebo_launch_file]),
        launch_arguments={
            'gui': 'true',
            'verbose': 'false',
            'pause': 'false',
            'world': PathJoinSubstitution([FindPackageShare(pkg_name), 'worlds', 'cafe.world'])
        }.items(),
        condition=IfCondition(use_sim)
    )

    # 3. robot_state_publisher
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        parameters=[{
            'robot_description': robot_description,
            'use_sim_time': use_sim
        }],
        output='screen'
    )

    # 4. controller_manager (ros2_control_node)
    controller_manager_node = Node(
        package='controller_manager',
        executable='ros2_control_node',
        parameters=[
            {'use_sim_time': use_sim},
            PathJoinSubstitution([
                FindPackageShare(pkg_name),
                'config',
                'my_controllers.yaml'
            ])
        ],
        output='screen'
    )

    # 5. spawner (joint_state_broadcaster)
    joint_state_spawner_node = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['joint_broad', '--controller-manager', '/controller_manager'],
        output='screen'
    )

    # 6. spawner (diff_drive_controller)
    diff_drive_spawner_node = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['diff_drive_controller', '--controller-manager', '/controller_manager'],
        output='screen'
    )

    # 7. Robot spawn
    spawn_entity_node = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        name='spawn_entity',
        arguments=[
            '-entity', 'diffbot',
            '-topic', 'robot_description',
            '-timeout', '60',
            '-x', '0.0', '-y', '0.0', '-z', '0.27',
            '-R', '0.0', '-P', '0.0', '-Y', '0.0'
        ],
        output='screen',
        condition=IfCondition(use_sim)
    )

    # gazebo.launch.py dosyasının sonuna ekleyin
    battery_publisher_node = Node(
        package='battery_monitor',
        executable='battery_publisher',
        name='battery_publisher',
        output='screen'
    )

    return LaunchDescription([
        gazebo_launch,
        robot_state_publisher_node,
        controller_manager_node,
        joint_state_spawner_node,
        diff_drive_spawner_node,
        spawn_entity_node,
        battery_publisher_node
    ])