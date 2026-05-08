import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():

    # Your hardcoded project path
    base_path = '/home/abdallah/nami_ws/src/nami_bot'

    # 1. Include your original Matrix & Bridge launch file
    spawn_launch_file = os.path.join(base_path, 'launch', 'spawn_nami.launch.py')
    spawn_nami = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(spawn_launch_file)
    )

    # 2. Launch RViz2 (Using your saved nami.rviz config!)
    rviz_config_file = os.path.join(base_path, 'rviz', 'nami.rviz')
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_config_file],
        parameters=[{'use_sim_time': True}],
        output='screen'
    )
    # --- ADD THIS NEW EKF BLOCK HERE ---
    ekf_config_file = os.path.join(base_path, 'config', 'ekf.yaml')
    ekf_node = Node(
        package='robot_localization',
        executable='ekf_node',
        name='ekf_filter_node',
        parameters=[ekf_config_file],
        output='screen'
    )
    # -----------------------------------
    # NEW: 2.5 Laser Filter Node (Cleaning the Dust)
    filter_config_file = os.path.join(base_path, 'config', 'scan_filter.yaml')
    laser_filter_node = Node(
        package='laser_filters',
        executable='scan_to_scan_filter_chain',
        name='scan_filter_node',
        parameters=[filter_config_file],
        remappings=[
            ('scan', '/scan_raw'),      # Input from Gazebo bridge
            ('scan_filtered', '/scan')  # Output out to SLAM
        ],
        output='screen'
    )
    
    # 3. Include the S.L.A.M. Toolbox (Now using your custom IMU params!)
    slam_config_file = os.path.join(base_path, 'config', 'slam_params.yaml')
    slam_launch_file = os.path.join(
        get_package_share_directory('slam_toolbox'),
        'launch',
        'online_async_launch.py'
    )
    slam_toolbox = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(slam_launch_file),
        launch_arguments={
            'use_sim_time': 'true',
            'slam_params_file': slam_config_file
        }.items()
    )

    # 4. Nav2 (Autonomous Navigation)
    nav2_launch_file = os.path.join(
        get_package_share_directory('nav2_bringup'),
        'launch',
        'navigation_launch.py'
    )
    nav2_system = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(nav2_launch_file),
        launch_arguments={'use_sim_time': 'true'}.items()
    )

    # 5. RQT Robot Steering (Smooth Manual Control)
    rqt_steering_node = Node(
        package='rqt_robot_steering',
        executable='rqt_robot_steering',
        name='rqt_robot_steering',
        output='log'
    )

    return LaunchDescription([
        spawn_nami,
        rviz_node,
        ekf_node,
        laser_filter_node,
        slam_toolbox,
        nav2_system,
        rqt_steering_node
    ])