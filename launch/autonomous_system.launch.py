from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
    pkg_dir = get_package_share_directory('autonomous_logistics_vehicle')
    config_file = os.path.join(pkg_dir, 'config', 'params.yaml')
    
    return LaunchDescription([
        DeclareLaunchArgument(
            'config_file',
            default_value=config_file,
          description='Path to config file'
      ),
        
        Node(
       package='autonomous_logistics_vehicle',
            executable='localization_node.py',
            name='localization_node',
            output='screen',
            parameters=[LaunchConfiguration('config_file')],
            remappings=[
                ('/lidar/points', '/lidar/points'),
                ('/imu/data', '/imu/data'),
             ('/odom/wheel', '/odom/wheel'),
            ]
      ),
        
        Node(
            package='autonomous_logistics_vehicle',
          executable='planning_control_node.py',
         name='planning_control_node',
            output='screen',
            parameters=[LaunchConfiguration('config_file')],
            remappings=[
                ('/localization/pose', '/localization/pose'),
          ('/control/command', '/control/command'),
        ]
        ),
        
        Node(
            package='autonomous_logistics_vehicle',
            executable='obstacle_avoidance_node.py',
          name='obstacle_avoidance_node',
       output='screen',
        parameters=[LaunchConfiguration('config_file')],
            remappings=[
                ('/perception/obstacles', '/perception/obstacles'),
                ('/localization/pose', '/localization/pose'),
            ]
        ),
        
        Node(
       package='autonomous_logistics_vehicle',
            executable='safety_manager_node.py',
            name='safety_manager_node',
            output='screen',
            parameters=[LaunchConfiguration('config_file')],
            remappings=[
            ('/localization/status', '/localization/status'),
                ('/safety/manual_override', '/safety/manual_override'),
             ('/safety/emergency_stop', '/safety/emergency_stop'),
            ]
        ),
        
        Node(
         package='rviz2',
            executable='rviz2',
            name='rviz2',
            arguments=['-d', os.path.join(pkg_dir, 'config', 'default.rviz')],
            output='screen'
        ),
    ])