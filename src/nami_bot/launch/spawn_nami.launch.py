import os
from launch import LaunchDescription
from launch.actions import ExecuteProcess, SetEnvironmentVariable # <-- NEW IMPORT
from launch_ros.actions import Node

def generate_launch_description():

    base_path = '/home/abdallah/nami_ws/src/nami_bot'
    urdf_file_path = os.path.join(base_path, 'urdf', 'nami.urdf')
    
    # CHANGE THIS to the actual name of the .sdf file inside your worlds folder!
    world_file_path = os.path.join(base_path, 'worlds', 'nami_maze.sdf')

    with open(urdf_file_path, 'r') as infp:
        robot_description = infp.read()

    # THE FIX: Tell Gazebo where to find your downloaded meshes and textures
    # This points to your 'models' and 'worlds' folders
    set_gz_resource_path = SetEnvironmentVariable(
        name='GZ_SIM_RESOURCE_PATH',
        value=[
            os.path.join(base_path, 'models'), ':', 
            os.path.join(base_path, 'worlds')
        ]
    )

    # 1. Start Gazebo with your custom world
    gazebo = ExecuteProcess(
        cmd=['gz', 'sim', world_file_path],
        output='screen'
    )

    # 2. Spawn N.A.M.I.
    spawn_entity = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=['-name', 'nami', '-file', urdf_file_path, '-z', '0.1'],
        output='screen'
    )

    # 3. The Bridge (with all your commas and pipes!)
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            '/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist',
            '/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan',
            '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
            '/imu@sensor_msgs/msg/Imu[gz.msgs.IMU',
            '/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry',
            '/points3d@sensor_msgs/msg/PointCloud2[gz.msgs.PointCloudPacked',
            '/camera/image_raw@sensor_msgs/msg/Image[gz.msgs.Image',
            '/joint_states@sensor_msgs/msg/JointState[gz.msgs.Model'
        ],
        remappings=[
            ('/scan', '/scan_raw')  # Route raw Gazebo scan to the filter
        ],
        output='screen'
    )
    # 4. Robot State Publisher
    rsp_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{
            'robot_description': robot_description,
            'use_sim_time': True,
            'publish_frequency': 20.0
        }],
        output='screen'
    )

    return LaunchDescription([
        set_gz_resource_path, # <-- MUST BE FIRST
        gazebo,
        spawn_entity,
        bridge,
        rsp_node
    ])