import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory("ur5_description"),
                "launch",
                "gazebo.launch.py"
            )
        )
    )

    controller = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory("ur5_controller"),
                "launch",
                "controller.launch.py"
            )
        )
    )

    moveit_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory("ur5_moveit"),
                "launch",
                "moveit.launch.py"
            )
        )
    )

    delayed_controller = TimerAction(
        period=50.0,
        actions=[controller]
    )

    delayed_moveit = TimerAction(
        period=60.0,
        actions=[moveit_launch]
    )

    return LaunchDescription([
        gazebo,
        delayed_controller,
        delayed_moveit
    ])