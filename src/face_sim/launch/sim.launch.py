import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


def generate_launch_description():
    sim_share = get_package_share_directory('face_sim')
    gz_share = get_package_share_directory('ros_gz_sim')
    world = os.path.join(sim_share, 'worlds', 'rotator.sdf')

    gz = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(gz_share, 'launch', 'gz_sim.launch.py')),
        launch_arguments={'gz_args': f'-r {world}'}.items())

    bridge = Node(
        package='ros_gz_bridge', executable='parameter_bridge',
        arguments=['/rotator/cmd_pos@std_msgs/msg/Float64]gz.msgs.Double'],
        output='screen')

    detector = Node(package='face_tracker', executable='face_detector', output='screen')

    return LaunchDescription([gz, bridge, detector])